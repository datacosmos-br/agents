# Claude Code

<!-- TOC START -->

- [Comportamento e descoberta nativa](#comportamento-e-descoberta-nativa)
- [Como configurar](#como-configurar)
- [Como precisa ser configurado na frota](#como-precisa-ser-configurado-na-frota)
- [Boas práticas (canônicas e de terceiros)](#boas-praticas-canonicas-e-de-terceiros)
- [Fontes](#fontes)

<!-- TOC END -->

## Comportamento e descoberta nativa

- **Instruções raiz:** lê `CLAUDE.md`, `.claude/CLAUDE.md` e `CLAUDE.local.md` do
  diretório de trabalho até a raiz. Desde a v2.1.277, lê `AGENTS.md` **apenas** quando
  não há `CLAUDE.md` no diretório ou acima dele (não lê `AGENTS.override.md` nem
  `.agents/` nativamente).
- **Regras com escopo:** `.claude/rules/*.md` (podem usar frontmatter de path/glob para
  ativar só em parte do repositório).
- **Skills:** `.claude/skills/<nome>/SKILL.md` (projeto) e
  `~/.claude/skills/<nome>/SKILL.md` (usuário), com divulgação progressiva (nome +
  descrição no prompt; corpo sob demanda ou via `/skill-name`).
- **Subagentes:** `.claude/agents/*.md` e `~/.claude/agents/*.md`, cada um com contexto
  isolado, ferramentas e `hooks`/`mcp.json` próprios.
- **Hooks determinísticos:** configurados em `.claude/settings.json` ou
  `~/.claude/settings.json` nos eventos `SessionStart`, `UserPromptSubmit`,
  `PreToolUse`, `PostToolUse`, `SubagentStart`, `SubagentStop`, `Stop`, `PreCompact`,
  `PostCompact`, `InstructionsLoaded` e `SessionEnd`.

## Como configurar

1. **Ponte para `AGENTS.md`:** em repositórios que usam `AGENTS.md` como raiz única,
   mantenha `CLAUDE.md` contendo apenas `@AGENTS.md` (como neste repositório) ou
   configure `Project instructions` em `/config` para `claude-md-and-agents-md`.
2. **Permissões e sandbox:** defina `permissions.allow`, `permissions.deny` e regras de
   sandbox em `.claude/settings.json` (compartilhado) ou `.claude/settings.local.json`
   (local, ignorado no Git).
3. **MCP:** declare servidores em `.mcp.json` (projeto) ou `~/.claude.json` /
3. **MCP:** declare servidores em `.mcp.json` (projeto) ou `~/.claude.json` (usuário).
## Como precisa ser configurado na frota

- O AI Hub materializa `~/.claude/skills/` e `~/.claude/rules/` a partir do catálogo
  neutro (`agents-governance`), mantendo `CLAUDE.md` nos projetos apenas como ponteiro
  `@AGENTS.md` quando necessário.
- Regras que não admitem exceção (ex.: bloqueio de comandos proibidos, validação de
  hook) devem ser impostas via `PreToolUse` / `PostToolUse` / `Stop` hooks, nunca
  confiando apenas em prosa.
- Em subagentes de revisão (`revisao-independente.md`), enviar apenas pedido, diff,
  docs/ADRs, regras de review do projeto e todos os comentários do PR, inclusive resolvidos, sem briefing do autor.

## Boas práticas (canônicas e de terceiros)

- **Manter `CLAUDE.md` curto e específico (60–250 linhas):** instruções infladas causam
  perda de aderência às regras críticas; o que não for universal vai para
  `.claude/rules/` ou `skills/` (Anthropic *Best Practices*; AgentLint 2026).
- **Modo de planejamento antes de editar:** usar `claude --permission-mode plan` ou
  `/plan` para mapear o código antes de alterar arquivos.
- **Dar ao agente uma verificação executável:** testes, linters ou `Stop` hooks com
  saída clara evitam que o agente pare quando o código "parece pronto" (OpenHands 2026).
- **Gerenciar contexto ativamente:** usar `/clear` entre tarefas não relacionadas e
  `/compact` com instruções de preservação de estado; delegar pesquisas pesadas a
  subagentes para não poluir a janela principal.

## Fontes

- [Claude Code Best Practices](https://code.claude.com/docs/en/best-practices)
- [How Claude remembers your project](https://code.claude.com/docs/en/memory)
- [Hooks reference](https://code.claude.com/docs/en/hooks)
- [Explore the .claude directory](https://code.claude.com/docs/en/claude-directory)
- [CLAUDE.md Best Practices (2026) —
  AgentLint](https://www.agentlint.app/blog/claude-md-best-practices-2026/)
- [10 Claude Code Best Practices —
  OpenHands](https://www.openhands.dev/blog/claude-code-best-practices-agentic-coding)
