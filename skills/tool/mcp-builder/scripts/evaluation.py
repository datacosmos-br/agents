# Modifications Copyright (c) 2026 Datacosmos. All rights reserved.
# SPDX-License-Identifier: Apache-2.0
"""MCP Server Evaluation Harness.

This script evaluates MCP servers by running test questions against them using Claude.
"""

from __future__ import annotations

import asyncio
import json
import re
import sys
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Literal, TypedDict, override

from anthropic import Anthropic
from anthropic.types import MessageParam, ToolParam
from defusedxml.ElementTree import parse
from pydantic import Field, ValidationError
from pydantic_settings import (
    BaseSettings,
    CliPositionalArg,
    CliSettingsSource,
    PydanticBaseSettingsSource,
    SettingsConfigDict,
)

if TYPE_CHECKING or not __package__:
    from connections import MCPConnection, create_connection
else:
    from scripts.connections import MCPConnection, create_connection


@dataclass
class ToolMetrics:
    """Measured calls for one tool, serialized only at the report boundary."""

    count: int = 0
    durations: list[float] = field(default_factory=list)


EVALUATION_PROMPT = """You are an AI assistant with access to tools.

When given a task, you MUST:
1. Use the available tools to complete the task
2. Provide summary of each step in your approach, wrapped in <summary> tags
3. Provide feedback on the tools provided, wrapped in <feedback> tags
4. Provide your final response, wrapped in <response> tags

Summary Requirements:
- In your <summary> tags, you must explain:
  - The steps you took to complete the task
  - Which tools you used, in what order, and why
  - The inputs you provided to each tool
  - The outputs you received from each tool
  - A summary for how you arrived at the response

Feedback Requirements:
- In your <feedback> tags, provide constructive feedback on the tools:
  - Comment on tool names: Are they clear and descriptive?
  - Comment on input parameters: Are they well-documented? Are required vs \
optional parameters clear?
  - Comment on descriptions: Do they accurately describe what the tool does?
  - Comment on any errors encountered during tool usage: Did the tool fail to \
execute? Did the tool return too many tokens?
  - Identify specific areas for improvement and explain WHY they would help
  - Be specific and actionable in your suggestions

Response Requirements:
- Your response should be concise and directly address what was asked
- Always wrap your final response in <response> tags
- If you cannot solve the task return <response>NOT_FOUND</response>
- For numeric responses, provide just the number
- For IDs, provide just the ID
- For names or text, provide the exact text requested
- Your response should go last"""


def parse_evaluation_file(file_path: Path) -> list[dict[str, str]]:
    """Parse XML evaluation file with qa_pair elements.

    Returns:
        Questions and answers in document order.

    """
    tree = parse(file_path, forbid_dtd=True)
    evaluations = []
    for qa_pair in tree.findall(".//qa_pair"):
        question_elem = qa_pair.find("question")
        answer_elem = qa_pair.find("answer")
        if question_elem is not None and answer_elem is not None:
            evaluations.append({
                "question": (question_elem.text or "").strip(),
                "answer": (answer_elem.text or "").strip(),
            })
    return evaluations


def extract_xml_content(text: str, tag: str) -> str | None:
    """Extract content from XML tags.

    Returns:
        The last matching tag's stripped text, or None when absent.

    """
    pattern = rf"<{tag}>(.*?)</{tag}>"
    matches = re.findall(pattern, text, re.DOTALL)
    return matches[-1].strip() if matches else None


async def agent_loop(
    client: Anthropic,
    model: str,
    question: str,
    tools: list[ToolParam],
    connection: MCPConnection,
) -> tuple[str, dict[str, ToolMetrics]]:
    """Run the agent loop with MCP tools.

    Returns:
        The assistant response and call statistics for each tool.

    """
    messages: list[MessageParam] = [{"role": "user", "content": question}]

    response = await asyncio.to_thread(
        client.messages.create,
        model=model,
        max_tokens=4096,
        system=EVALUATION_PROMPT,
        messages=messages,
        tools=tools,
    )

    messages.append({"role": "assistant", "content": response.content})

    tool_metrics: dict[str, ToolMetrics] = {}

    while response.stop_reason == "tool_use":
        tool_use = next(block for block in response.content if block.type == "tool_use")
        tool_name = tool_use.name
        tool_input = tool_use.input

        tool_start_ts = time.time()
        tool_result = await connection.call_tool(tool_name, tool_input)
        tool_response = json.dumps([
            block.model_dump(mode="json", by_alias=True, exclude_none=True)
            for block in tool_result
        ])
        tool_duration = time.time() - tool_start_ts

        if tool_name not in tool_metrics:
            tool_metrics[tool_name] = ToolMetrics()
        tool_metrics[tool_name].count += 1
        tool_metrics[tool_name].durations.append(tool_duration)

        messages.append({
            "role": "user",
            "content": [
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use.id,
                    "content": tool_response,
                }
            ],
        })

        response = await asyncio.to_thread(
            client.messages.create,
            model=model,
            max_tokens=4096,
            system=EVALUATION_PROMPT,
            messages=messages,
            tools=tools,
        )
        messages.append({"role": "assistant", "content": response.content})

    response_text = next(
        block.text for block in response.content if block.type == "text"
    )
    return response_text, tool_metrics


class _TaskResult(TypedDict):
    question: str
    expected: str
    actual: str | None
    score: int
    total_duration: float
    tool_calls: dict[str, dict[str, int | list[float]]]
    num_tool_calls: int
    summary: str | None
    feedback: str | None


async def evaluate_single_task(
    client: Anthropic,
    model: str,
    qa_pair: dict[str, str],
    tools: list[ToolParam],
    connection: MCPConnection,
) -> _TaskResult:
    """Evaluate a single QA pair with the given tools.

    Returns:
        The expected and observed responses, score, feedback and measurements.

    """
    start_time = time.time()

    response, tool_metrics = await agent_loop(
        client, model, qa_pair["question"], tools, connection
    )

    response_value = extract_xml_content(response, "response")
    summary = extract_xml_content(response, "summary")
    feedback = extract_xml_content(response, "feedback")

    duration_seconds = time.time() - start_time

    return {
        "question": qa_pair["question"],
        "expected": qa_pair["answer"],
        "actual": response_value,
        "score": int(response_value == qa_pair["answer"]) if response_value else 0,
        "total_duration": duration_seconds,
        "tool_calls": {name: asdict(metrics) for name, metrics in tool_metrics.items()},
        "num_tool_calls": sum(
            len(metrics.durations) for metrics in tool_metrics.values()
        ),
        "summary": summary,
        "feedback": feedback,
    }


REPORT_HEADER = """
# Evaluation Report

## Summary

- **Accuracy**: {correct}/{total} ({accuracy:.1f}%)
- **Average Task Duration**: {average_duration_s:.2f}s
- **Average Tool Calls per Task**: {average_tool_calls:.2f}
- **Total Tool Calls**: {total_tool_calls}

---
"""

TASK_TEMPLATE = """
### Task {task_num}

**Question**: {question}
**Ground Truth Answer**: `{expected_answer}`
**Actual Answer**: `{actual_answer}`
**Correct**: {correct_indicator}
**Duration**: {total_duration:.2f}s
**Tool Calls**: {tool_calls}

**Summary**
{summary}

**Feedback**
{feedback}

---
"""


async def run_evaluation(eval_path: Path, connection: MCPConnection, model: str) -> str:
    """Run evaluation with MCP server tools.

    Returns:
        The Markdown report containing the summary and each task's metrics.

    """
    client = Anthropic()

    tools = await connection.list_tools()

    qa_pairs = parse_evaluation_file(eval_path)

    results = []
    for qa_pair in qa_pairs:
        result = await evaluate_single_task(client, model, qa_pair, tools, connection)
        results.append(result)

    correct = sum(r["score"] for r in results)
    accuracy = (correct / len(results)) * 100 if results else 0
    average_duration_s = (
        sum(r["total_duration"] for r in results) / len(results) if results else 0
    )
    average_tool_calls = (
        sum(r["num_tool_calls"] for r in results) / len(results) if results else 0
    )
    total_tool_calls = sum(r["num_tool_calls"] for r in results)

    report = REPORT_HEADER.format(
        correct=correct,
        total=len(results),
        accuracy=accuracy,
        average_duration_s=average_duration_s,
        average_tool_calls=average_tool_calls,
        total_tool_calls=total_tool_calls,
    )

    report += "".join([
        TASK_TEMPLATE.format(
            task_num=i + 1,
            question=qa_pair["question"],
            expected_answer=qa_pair["answer"],
            actual_answer=result["actual"] or "N/A",
            correct_indicator="✅" if result["score"] else "❌",
            total_duration=result["total_duration"],
            tool_calls=json.dumps(result["tool_calls"], indent=2),
            summary=result["summary"] or "N/A",
            feedback=result["feedback"] or "N/A",
        )
        for i, (qa_pair, result) in enumerate(zip(qa_pairs, results, strict=False))
    ])

    return report


def parse_headers(header_list: list[str]) -> dict[str, str]:
    """Parse header strings in format 'Key: Value' into a dictionary.

    Returns:
        HTTP header names mapped to trimmed values.

    """
    headers: dict[str, str] = {}
    if not header_list:
        return headers

    for header in header_list:
        if ":" in header:
            key, value = header.split(":", 1)
            headers[key.strip()] = value.strip()
    return headers


def parse_env_vars(env_list: list[str]) -> dict[str, str]:
    """Parse environment variable strings in format 'KEY=VALUE' into a dictionary.

    Returns:
        Environment variables mapped to trimmed values.

    """
    env: dict[str, str] = {}
    if not env_list:
        return env

    for env_var in env_list:
        if "=" in env_var:
            key, value = env_var.split("=", 1)
            env[key.strip()] = value.strip()
    return env


class _Options(BaseSettings):
    """Evaluate MCP servers using test questions.

    Examples:
      python evaluation.py -t stdio -c python -a my_server.py -m MODEL eval.xml
      python evaluation.py -t sse -u https://example.com/mcp -H "Key: value" \
-m MODEL eval.xml
      python evaluation.py -t http -u https://example.com/mcp -m MODEL eval.xml

    """

    model_config = SettingsConfigDict(
        cli_enforce_required=True,
        cli_hide_none_type=True,
        cli_shortcuts={
            "transport": "t",
            "model": "m",
            "command": "c",
            "args": "a",
            "env": "e",
            "url": "u",
            "header": "H",
            "output": "o",
        },
    )
    eval_file: CliPositionalArg[Path] = Field(description="Path to evaluation XML file")
    transport: Literal["stdio", "sse", "http"] = Field(
        default="stdio", description="Transport type"
    )
    model: str = Field(
        description="Model selected from the model pipeline's published generation"
    )
    command: str | None = Field(default=None, description="Server command (stdio only)")
    args: list[str] = Field(
        default_factory=list, description="Command arguments (stdio only)"
    )
    env: list[str] = Field(default_factory=list, description="KEY=VALUE (stdio only)")
    url: str | None = Field(default=None, description="MCP server URL (sse/http only)")
    header: list[str] = Field(
        default_factory=list,
        description="Header in 'Key: Value' format (sse/http only)",
    )
    output: Path | None = Field(
        default=None, description="Report destination (default: stdout)"
    )

    @classmethod
    @override
    def settings_customise_sources(
        cls,
        settings_cls: type[BaseSettings],
        init_settings: PydanticBaseSettingsSource,
        **_sources: PydanticBaseSettingsSource,
    ) -> tuple[PydanticBaseSettingsSource, ...]:
        """Keep ambient variables out of server commands and credentials.

        Returns:
            Only explicit arguments supplied to the model.

        """
        del settings_cls
        return (init_settings,)


_MULTI_OPTIONS = frozenset({"-a", "--args", "-e", "--env", "-H", "--header"})


def _expand_options(tokens: list[str]) -> list[str]:
    """Expand grouped values into repeatable flags, reserving the XML argument.

    Returns:
        CLI tokens with one option per value.

    """
    expanded: list[str] = []
    has_file = False
    index = 0
    while index < len(tokens):
        option = tokens[index]
        expanded.append(option)
        index += 1
        if option == "--":
            expanded.extend(tokens[index:])
            break
        if not option.startswith("-"):
            has_file = True
            continue
        if "=" in option or (not option.startswith("--") and len(option) > len("-a")):
            continue
        if index == len(tokens) or tokens[index].startswith("-"):
            continue
        expanded.append(tokens[index])
        index += 1
        if option in _MULTI_OPTIONS:
            while index < len(tokens) and not tokens[index].startswith("-"):
                if index == len(tokens) - 1 and not has_file:
                    break
                expanded.extend((option, tokens[index]))
                index += 1
    return expanded


def _options() -> _Options:
    parser = CliSettingsSource(_Options).root_parser
    arguments = parser.parse_args(_expand_options(sys.argv[1:]))
    try:
        return _Options.model_validate(vars(arguments))
    except ValidationError as error:
        sys.stderr.write(error.errors(include_input=False)[0]["msg"] + "\n")
        raise SystemExit(2) from error


async def main() -> None:
    """Evaluate the selected transport and publish the requested report."""
    args = _options()

    if not args.eval_file.exists():
        sys.exit(1)

    headers = parse_headers(args.header) if args.header else None
    env_vars = parse_env_vars(args.env) if args.env else None

    try:
        connection = create_connection(
            transport=args.transport,
            command=args.command,
            args=args.args,
            env=env_vars,
            url=args.url,
            headers=headers,
        )
    except ValueError:
        sys.exit(1)

    async with connection:
        report = await run_evaluation(args.eval_file, connection, args.model)

        if args.output:
            args.output.write_text(report, encoding="utf-8")
        else:
            sys.stdout.write(report)


if __name__ == "__main__":
    asyncio.run(main())
