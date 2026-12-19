# Cursor

<!-- TOC START -->

- [Comportamento e descoberta nativa](#comportamento-e-descoberta-nativa)
- [Como configurar](#como-configurar)
- [Como precisa ser configurado na frota](#como-precisa-ser-configurado-na-frota)
- [Boas práticas (canônicas e de terceiros)](#boas-praticas-canonicas-e-de-terceiros)
- [Fontes](#fontes)

<!-- TOC END -->

## Comportamento e descoberta nativa

- **Instruções raiz:** lê `AGENTS.md` e `CLAUDE.md` na raiz do projeto e em subpastas.
- **Regras com escopo:** `.cursor/rules/*.mdc` (a extensão `.mdc` é obrigatória;
  arquivos `.md` nessa pasta são ignorados). Suporta frontmatter com `description`,
  `globs` e `alwaysApply: true/false`. Regras aplicam-se apenas ao Agent (não afetam Tab
  nem Bugbot).
- **Skills e Subagentes:** skills em `.cursor/skills/<nome>/SKILL.md` (e também lê
  `~/.claude/skills/`); subagentes customizados em `.cursor/agents/` (além dos nativos
  `Explore` e `Browser`).
- **Hooks:** sistema de hooks de terceiros compatível via `hooks.json` (eventos de ciclo
  de vida com matchers JSON).
- **MCP:** `.cursor/mcp.json` (projeto) e `~/.cursor/mcp.json` (global); em caso de
  conflito de nome, o projeto vence.

## Como configurar

1. **Regras `.mdc`:** manter cada arquivo `.mdc` abaixo de 500 linhas; usar `globs` para
   regras específicas de linguagem/pasta em vez de `alwaysApply: true`.
2. **MCP:** declarar servidores em `~/.cursor/mcp.json` para disponibilidade global.
3. **Cloud Agents:** configurar ambiente e acesso ao repositório antes de disparar
   execuções remotas.

## Como precisa ser configurado na frota

- O Cursor lê `AGENTS.md` nativamente e pode consumir `~/.claude/skills/` e
  `~/.claude/agents/` — evitar duplicar regras em `.cursor/rules/` dentro dos
  repositórios gerenciados.
- Manter `.cursor/` ignorado no `.gitignore` dos projetos (conforme
  `config/codegen.yaml`).

## Boas práticas (canônicas e de terceiros)

- **Regras curtas e direcionadas:** preferir `AGENTS.md` simples na raiz e `.mdc` apenas
  quando precisar de `globs` por extensão/diretório.
- **Subagentes isolados:** usar `Explore` para leitura ampla sem poluir o contexto da
  tarefa principal.

## Fontes

- [Cursor — Complete Guide to AI Agent
  Capabilities](https://rafalsarniak.com/en/articles/cursor-complete-guide-to-AI-agent-capabilities-and-configuration/)
- [Cursor Tutorial & Rules
  Guide](https://www.nxcode.io/resources/news/cursor-tutorial-beginners-2026)
- [Cursor Forum — Agent Plugins & Cross-Ecosystem
  Loading](https://forum.cursor.com/t/agent-plugins-isolated-packaging-lifecycle-management-for-sub-agents-skills-hooks-rules-incl-agent-md-across-cursor-ide-cli/151250)
