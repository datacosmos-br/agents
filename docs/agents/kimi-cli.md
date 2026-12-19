# Kimi Code CLI

<!-- TOC START -->

- [Comportamento e descoberta nativa](#comportamento-e-descoberta-nativa)
- [Como configurar](#como-configurar)
- [Como precisa ser configurado na frota](#como-precisa-ser-configurado-na-frota)
- [Boas práticas (canônicas e de terceiros)](#boas-praticas-canonicas-e-de-terceiros)
- [Fontes](#fontes)

<!-- TOC END -->

## Comportamento e descoberta nativa

- **Versão atual vs legada:** `MoonshotAI/kimi-code` (TypeScript, binário único, ativo)
  substituiu `MoonshotAI/kimi-cli` (Python, arquivado). Afirmação apoiada apenas em
  fontes de terceiros; não verificada em fonte canônica da Moonshot.
- **Instruções raiz:** lê `AGENTS.md` por diretório.
- **Configuração e Estado:** `~/.kimi/config.toml` (timeouts de MCP em `[mcp]`, modelo,
  provedor), logs e sessões em `~/.kimi/`.
- **Skills:** prefere `~/.config/agents/skills/` (compatível com `SKILL.md`).
- **MCP:** configurado em `mcp.json` (editável manualmente ou via `/mcp-config`) ou
  passado via `--mcp-config-file PATH`.

## Como configurar

1. **Instalação:** usar `kimi-code` (não o legado `kimi-cli`).
2. **MCP e timeouts:** declarar servidores em `~/.kimi/mcp.json` e ajustar timeouts em
   `~/.kimi/config.toml` sob `[mcp]`.

## Como precisa ser configurado na frota

- O AI Hub sincroniza skills para `~/.config/agents/skills/` (ou linka para
  `~/.agents/skills/`) e mantém `AGENTS.md` como instrução raiz.
- Manter `~/.kimi/` fora dos repositórios.

## Boas práticas (canônicas e de terceiros)

- **Plugins para pacotes completos:** agrupar skills, agentes customizados e MCP em
  plugins quando distribuir fluxos de equipe.
- **Timeouts explícitos de MCP:** configurar `[mcp]` em `config.toml` para evitar
  travamentos em servidores lentos.

## Fontes

- [MoonshotAI/kimi-cli (arquivado) — referência
  histórica](https://github.com/MoonshotAI/kimi-cli)
- [Kimi Code CLI Guide: Setup, MCP, and Kimi CLI
  Differences](https://decodo.com/blog/kimi-code-cli)
- [How to Use Kimi Code CLI
  (2026)](https://www.codeagentswarm.com/en/guides/how-to-use-kimi-code)
