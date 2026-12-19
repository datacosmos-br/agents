# Agentes da frota: comportamento, configuração e boas práticas

<!-- TOC START -->

- [Matriz comparativa dos 10 agentes](#matriz-comparativa-dos-10-agentes)
- [Princípios transversais (fontes canônicas e de
  terceiros)](#principios-transversais-fontes-canonicas-e-de-terceiros)
- [Perfis neutros em `agents/`](#perfis-neutros-em-agents)
- [Dossiês por agente](#dossies-por-agente)

<!-- TOC END -->

Este diretório documenta os 10 agentes da frota consumidos pela governança
(`agents-governance` + AI Hub): como cada agente descobre instruções, skills, regras,
hooks, subagentes e servidores MCP; como precisa ser configurado; e quais boas práticas
vêm de suas fontes canônicas e de estudos empíricos de terceiros.

## Matriz comparativa dos 10 agentes

| Agente             | Instrução raiz nativa                                               | Regras / escopo                                        | Skills (`SKILL.md`)                                          | Hooks de ciclo de vida                                                           | Config principal                                                      | Subagentes                                   |
| ------------------ | ------------------------------------------------------------------- | ------------------------------------------------------ | ------------------------------------------------------------ | -------------------------------------------------------------------------------- | --------------------------------------------------------------------- | -------------------------------------------- |
| **Claude Code**    | `CLAUDE.md` (lê `AGENTS.md` só sem `CLAUDE.md` ou via `@AGENTS.md`) | `.claude/rules/*.md`                                   | `.claude/skills/` e `~/.claude/skills/`                      | `SessionStart`, `PreToolUse`, `PostToolUse`, `Stop`, `PreCompact`, `PostCompact` | `.claude/settings.json` / `~/.claude/settings.json`                   | `.claude/agents/*.md`                        |
| **Codex CLI**      | `AGENTS.md` + `AGENTS.override.md` (limite padrão 32 KiB)           | Hierárquico até raiz Git                               | `.agents/skills/` e `~/.agents/skills/` (invocação `$skill`) | Hooks confiáveis por pasta (`/hooks`)                                            | `.codex/config.toml` / `~/.codex/config.toml`                         | `[agents]` em `config.toml`                  |
| **Gemini CLI**     | `GEMINI.md` (configurável via `context.fileName`)                   | Hierárquico + extensões                                | `.gemini/skills/` e `~/.gemini/skills/`                      | Hooks em `settings.json` / extensões                                             | `.gemini/settings.json` / `~/.gemini/settings.json`                   | Subagentes via extensões/config              |
| **Antigravity**    | `AGENTS.md` e `GEMINI.md`                                           | `.agents/rules/*.md` (`always_on` vs `model_decision`) | `.agents/skills/*/SKILL.md` e `~/.gemini/config/`            | `hooks.json`                                                                     | `~/.gemini/config/`, `skills.json`, `plugins.json`, `mcp_config.json` | Subagentes nativos + SDK Python              |
| **Cursor**         | `AGENTS.md` e `CLAUDE.md`                                           | `.cursor/rules/*.mdc` (`alwaysApply`, `globs`)         | `.cursor/skills/` + `~/.claude/skills/`                      | `hooks.json` (third-party hooks)                                                 | `.cursor/mcp.json` / `~/.cursor/mcp.json`                             | `.cursor/agents/` (Explore, Browser, custom) |
| **GitHub Copilot** | `.github/copilot-instructions.md` + `AGENTS.md`                     | `.github/instructions/**/*.instructions.md`            | `.github/skills/` / `~/.copilot/skills/`                     | Hooks de agente / Cloud Agent                                                    | `.github/prompts/*.prompt.md` + MCP config                            | `.github/agents/*.agent.md`                  |
| **OpenCode**       | `AGENTS.md` (fallback `CLAUDE.md`)                                  | `instructions` em `opencode.json`                      | `.opencode/skills/` e `~/.agents/skills/`                    | Plugins JS/TS (eventos de servidor/sessão)                                       | `opencode.json` / `~/.config/opencode/opencode.json`                  | `.opencode/agents/<name>.md`                 |
| **Kilo Code**      | `AGENTS.md` + `.kilocode/rules/`                                    | `.kilocode/rules/` + Custom Modes                      | `.kilocode/skills/` e `.agents/skills/`                      | Workflows (`.kilocode/workflows/`)                                               | Modos + MCP em config do IDE/CLI                                      | Custom Modes + subagentes                    |
| **Kimi Code CLI**  | `AGENTS.md`                                                         | Hierárquico por diretório                              | `~/.config/agents/skills/` e projeto                         | Slash commands + config                                                          | `~/.kimi/config.toml` + `mcp.json`                                    | Custom agents via plugins                    |
| **Hermes Agent**   | `SOUL.md` (`~/.hermes/SOUL.md`) + `MEMORY.md` / `USER.md`           | `SOUL.md` + perfis isolados                            | `~/.hermes/skills/` (padrão `agentskills.io`, auto-criadas)  | Cron + background review + gateway                                               | `~/.hermes/config.yaml` + `.env`                                      | Perfis isolados + Bot Mode                   |

## Princípios transversais (fontes canônicas e de terceiros)

1. **Arquivo raiz enxuto (60–250 linhas, < 32 KiB):** instrução raiz (`AGENTS.md`,
   `CLAUDE.md`, `GEMINI.md`) guarda apenas o que o agente não infere do código (comandos
   canônicos, restrições arquiteturais, armadilhas de ambiente). Estudos empíricos
   (AgentLint 2026 em 4.533 repos; Anthropic *Lost in the Middle* / *Effective Context
   Engineering*) mostram degradação de adesão quando regras competem por atenção no meio
   de arquivos longos.
2. **Divulgação progressiva em 3 camadas:** (a) nome + descrição no índice sempre ativo
   (`capsule_summary` / frontmatter), (b) corpo da skill sob demanda, (c) `references/`
   e `scripts/` apenas quando o ramo exige.
3. **Hooks determinísticos vs instruções consultivas:** regras que não admitem exceção
   (ex.: `make check` no commit, bloqueio de leitura/escrita sensível, validação de
   fronteira) devem ser impostas por hooks ou gates de CI, nunca apenas por prosa.
4. **Verificação executável antes de declarar conclusão:** todo agente precisa de um
   comando que retorne exit code e saída mensurável (`make lints`, `make tests`, `make
   check`), complementado por revisor independente com contexto limpo
   (`rules/workflow/revisao-independente.md`).
5. **Projeção única pelo AI Hub:** conforme
   [ADR-0022](../adr/ADR-0022-home-global-materialized-projection.md) e
   [ADR-0045](../adr/ADR-0045-registered-rigs-carry-no-tooling-artifacts.md), este
   repositório é a autoridade semântica; o AI Hub materializa `~/.agents/` e adapta cada
   home de agente sem copiar skills/regras para dentro de projetos consumidores.

## Perfis neutros em `agents/`

Os perfis em `agents/agent-wide/` e `agents/project-wide/` seguem contrato validado por
[`agent_profiles.py`](../../src/agents_governance/agent_profiles.py):

- **Distribuição:** `agent-wide` exige `activation:always`; `project-wide` proíbe
  `activation:always` (usa `activation:opt-in` ou `activation:detected` com `detect:*`)
  e proíbe referências não portáveis a host/home/tools internos.
- **Modos:** `mode:debug`, `mode:execute`, `mode:operate`, `mode:plan` ou `mode:review`.
- **Capacidades neutras (`tools`):** apenas `filesystem:{read,write,grep,glob}`,
  `shell:execute`, `web:{fetch,search}` e `mcp:<server>:<tool>`.
- **Sem `model` fixo:** perfis neutros não declaram modelo; o adaptador do provedor/AI
  Hub resolve o modelo em runtime.
- **Defesa contra prompt injection:** composta automaticamente de
  [`rules/security/prompt-defense.md`](../../rules/security/prompt-defense.md) (proibido
  duplicar inline).

## Dossiês por agente

- [Claude Code](claude-code.md)
- [Codex CLI](codex.md)
- [Gemini CLI](gemini-cli.md)
- [Antigravity](antigravity.md)
- [Cursor](cursor.md)
- [GitHub Copilot](copilot.md)
- [OpenCode](opencode.md)
- [Kilo Code](kilo-code.md)
- [Kimi Code CLI](kimi-cli.md)
- [Hermes Agent](hermes.md)
