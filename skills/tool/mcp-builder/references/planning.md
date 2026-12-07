# Pesquisa e planejamento MCP

Leia antes de definir ferramentas, contratos e arquitetura. A biblioteca ao final
indica a documentação a carregar em cada fase e para a linguagem escolhida.

## Sumário

- [Visão geral](#overview)
- [Pesquisa e plano](#phase-1-deep-research-and-planning)
- [Princípios para agentes](#11-understand-agent-centric-design-principles)
- [Protocolo](#13-study-mcp-protocol-documentation)
- [Frameworks e SDKs](#14-study-framework-documentation)
- [API do serviço](#15-exhaustively-study-api-documentation)
- [Plano de implementação](#16-create-a-comprehensive-implementation-plan)
- [Biblioteca de referências](#reference-files)

## Overview

To create high-quality MCP (Model Context Protocol) servers that enable LLMs to
effectively interact with external services, use this skill. An MCP server provides
tools that allow LLMs to access external services and APIs. The quality of an MCP server
is measured by how well it enables LLMs to accomplish real-world tasks using the tools
provided.

---

## Process

### 🚀 High-Level Workflow

Creating a high-quality MCP server involves four main phases:

#### Phase 1: Deep Research and Planning

##### 1.1 Understand Agent-Centric Design Principles

Before diving into implementation, understand how to design tools for AI agents by
reviewing these principles:

**Build for Workflows, Not Just API Endpoints:**

- Don't simply wrap existing API endpoints - build thoughtful, high-impact workflow
  tools
- Consolidate related operations (e.g., `schedule_event` that both checks availability
  and creates event)
- Focus on tools that enable complete tasks, not just individual API calls
- Consider what workflows agents actually need to accomplish

**Optimize for Limited Context:**

- Agents have constrained context windows - make every token count
- Return high-signal information, not exhaustive data dumps
- Provide "concise" vs "detailed" response format options
- Default to human-readable identifiers over technical codes (names over IDs)
- Consider the agent's context budget as a scarce resource

**Design Actionable Error Messages:**

- Error messages should guide agents toward correct usage patterns
- Suggest specific next steps: "Try using filter='active_only' to reduce results"
- Make errors educational, not just diagnostic
- Help agents learn proper tool usage through clear feedback

**Follow Natural Task Subdivisions:**

- Tool names should reflect how humans think about tasks
- Group related tools with consistent prefixes for discoverability
- Design tools around natural workflows, not just API structure

**Use Evaluation-Driven Development:**

- Create realistic evaluation scenarios early
- Let agent feedback drive tool improvements
- Prototype quickly and iterate based on actual agent performance

##### 1.3 Study MCP Protocol Documentation

**Fetch the latest MCP protocol documentation:**

Use WebFetch to load: `https://modelcontextprotocol.io/llms-full.txt`

This comprehensive document contains the complete MCP specification and guidelines.

##### 1.4 Study Framework Documentation

**Load and read the following reference files:**

- **MCP Best Practices**:
  [📋 View Best Practices](../reference/mcp_best_practices-part1.md) - Core guidelines
  for all MCP servers

**For Python implementations, also load:**

- **Python SDK Documentation**: use the URL owned by
  [sdk-docs.md](sdk-docs.md)
- [🐍 Python Implementation Guide](../reference/python_mcp_server-part1.md) -
  Python-specific best practices and examples

**For Node/TypeScript implementations, also load:**

- **TypeScript SDK Documentation**: use the URL owned by
  [sdk-docs.md](sdk-docs.md)
- [⚡ TypeScript Implementation Guide](../reference/node_mcp_server-part1.md) -
  Node/TypeScript-specific best practices and examples

##### 1.5 Exhaustively Study API Documentation

To integrate a service, read through **ALL** available API documentation:

- Official API reference documentation
- Authentication and authorization requirements
- Rate limiting and pagination patterns
- Error responses and status codes
- Available endpoints and their parameters
- Data models and schemas

**To gather comprehensive information, use web search and the WebFetch tool as needed.**

##### 1.6 Create a Comprehensive Implementation Plan

Based on your research, create a detailed plan that includes:

**Tool Selection:**

- List the most valuable endpoints/operations to implement
- Prioritize tools that enable the most common and important use cases
- Consider which tools work together to enable complex workflows

**Shared Utilities and Helpers:**

- Identify common API request patterns
- Plan pagination helpers
- Design filtering and formatting utilities
- Plan error handling strategies

**Input/Output Design:**

- Define input validation models (Pydantic for Python, Zod for TypeScript)
- Design consistent response formats (e.g., JSON or Markdown), and configurable levels
  of detail (e.g., Detailed or Concise)
- Plan for large-scale usage (thousands of users/resources)
- Implement character limits and truncation strategies (e.g., 25,000 tokens)

**Error Handling Strategy:**

- Plan graceful failure modes
- Design clear, actionable, LLM-friendly, natural language error messages which prompt
  further action
- Consider rate limiting and timeout scenarios
- Handle authentication and authorization errors

---

## Reference Files

### 📚 Documentation Library

Load these resources as needed during development:

#### Core MCP Documentation (Load First)

- **MCP Protocol**: Fetch from `https://modelcontextprotocol.io/llms-full.txt` -
  Complete MCP specification
- [📋 MCP Best Practices](../reference/mcp_best_practices-part1.md) - Universal MCP
  guidelines including:
  - Server and tool naming conventions
  - Response format guidelines (JSON vs Markdown)
  - Pagination best practices
  - Character limits and truncation strategies
  - Tool development guidelines
  - Security and error handling standards

#### SDK Documentation (Load During Phase 1/2)

- **Python SDK**: fetch the README URL from
  [sdk-docs.md](sdk-docs.md)
- **TypeScript SDK**: fetch the README URL from
  [sdk-docs.md](sdk-docs.md)

#### Language-Specific Implementation Guides (Load During Phase 2)

- [🐍 Python Implementation Guide](../reference/python_mcp_server-part1.md) - Complete
  Python/FastMCP guide with:
  - Server initialization patterns
  - Pydantic model examples
  - Tool registration with `@mcp.tool`
  - Complete working examples
  - Quality checklist

- [⚡ TypeScript Implementation Guide](../reference/node_mcp_server-part1.md) - Complete
  TypeScript guide with:
  - Project structure
  - Zod schema patterns
  - Tool registration with `server.registerTool`
  - Complete working examples
  - Quality checklist

#### Evaluation Guide (Load During Phase 4)

- [✅ Evaluation Guide](../reference/evaluation-part1.md) - Complete evaluation creation
  guide with:
  - Question creation guidelines
  - Answer verification strategies
  - XML format specifications
  - Example questions and answers
  - Running an evaluation with the provided scripts
