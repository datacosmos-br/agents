# OpenCode

<!-- TOC START -->

- [Comportamento e descoberta nativa](#comportamento-e-descoberta-nativa)
- [Como configurar](#como-configurar)
- [Como precisa ser configurado na frota](#como-precisa-ser-configurado-na-frota)
- [Boas práticas (canônicas e de terceiros)](#boas-praticas-canonicas-e-de-terceiros)
- [Fontes](#fontes)

<!-- TOC END -->

## Comportamento e descoberta nativa

- **Instruções raiz:** lê `AGENTS.md` nativamente (e faz fallback para `CLAUDE.md` em
  pastas sem `AGENTS.md`).
- **Configuração:** `opencode.json` no projeto, `~/.config/opencode/opencode.json` no
  usuário e `/etc/opencode/opencode.json` no sistema.
- **Skills, Comandos e Agentes:** `.opencode/skills/`, `.opencode/commands/`,
  `.opencode/agents/<nome>.md` (e também lê `~/.agents/skills/`).
- **Plugins e Permissões:** plugins JS/TS configurados em `opencode.json` (podem expor
  ferramentas, hooks e integrações); permissões ordenadas por `allow`, `deny` e `ask`
  por caminho, comando, URL, skill ou agente.
- **MCP:** servidores locais (stdio) e remotos configurados em `opencode.json`.

## Como configurar

1. **`~/.config/opencode/opencode.json`:** configurar provedores/modelos, servidores
   MCP, plugins e políticas de permissão (`allow`/`deny`/`ask`).
2. **Comandos e Agentes:** definir comandos em Markdown com frontmatter (`description`,
   `agent`, `model`) e `$ARGUMENTS`.

## Como precisa ser configurado na frota

- O AI Hub publica `~/.config/opencode/AGENTS.md` (cápsula neutra) e `~/.agents/skills/`
  compartilhado.
- Usar a skill `opencode-handoff` quando for necessário exportar/reconstruir uma sessão
  OpenCode para inspeção ou continuação no Codex.

## Boas práticas (canônicas e de terceiros)

- **Permissões explícitas:** restringir comandos destrutivos com regras `deny`/`ask` em
  `opencode.json`.
- **LSP e formatadores integrados:** conectar LSP e formatadores do projeto para
  feedback imediato após edições.

## Fontes

- [OpenCode Config](https://opencode.ai/docs/config/)
- [OpenCode Instructions](https://opencode.ai/docs/instructions/)
- [OpenCode Skills](https://opencode.ai/docs/skills/)
- [OpenCode Agents](https://opencode.ai/docs/agents/)
- [OpenCode Permissions](https://opencode.ai/docs/permissions/)
