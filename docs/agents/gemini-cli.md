# Gemini CLI

<!-- TOC START -->

- [Comportamento e descoberta nativa](#comportamento-e-descoberta-nativa)
- [Como configurar](#como-configurar)
- [Como precisa ser configurado na frota](#como-precisa-ser-configurado-na-frota)
- [Boas práticas (canônicas e de terceiros)](#boas-praticas-canonicas-e-de-terceiros)
- [Fontes](#fontes)

<!-- TOC END -->

## Comportamento e descoberta nativa

- **Instruções raiz:** lê `GEMINI.md` hierarquicamente (global `~/.gemini/GEMINI.md` e
  do CWD até a raiz do projeto). O campo `context.fileName` em `settings.json` permite
  configurar uma lista de nomes de arquivo (ex.: `["AGENTS.md", "GEMINI.md"]`) para ler
  `AGENTS.md` nativamente.
- **Comandos customizados:** arquivos TOML em `.gemini/commands/` ou
  `~/.gemini/commands/` expostos como slash commands.
- **Skills e extensões:** suporta skills (`SKILL.md`), hooks e extensões instaláveis via
  `gemini extensions install` (que empacotam `GEMINI.md`, MCP, comandos, skills e
  hooks).
- **MCP:** configurado em `mcpServers` dentro de `~/.gemini/settings.json` ou
  `.gemini/settings.json` (ou via `gemini mcp add`).

## Como configurar

1. **`~/.gemini/settings.json`:** configurar `context.fileName` para incluir
   `AGENTS.md`, além de `mcpServers` e políticas de aprovação/sandbox.
2. **Extensões vs MCP isolado:** usar `mcpServers` para ferramentas simples e extensões
   apenas quando um pacote completo (comandos + contexto + hooks) for necessário.

## Como precisa ser configurado na frota

- Configurar `context.fileName: ["AGENTS.md", "GEMINI.md"]` no `~/.gemini/settings.json`
  gerenciado pelo AI Hub para que o Gemini CLI leia `AGENTS.md` sem exigir `GEMINI.md`
  duplicado nos repositórios.
- Manter `.gemini/` fora dos repositórios de projeto (ignorado em `.gitignore` conforme
  `config/codegen.yaml`).

## Boas práticas (canônicas e de terceiros)

- **Contexto conciso e hierárquico:** evitar `GEMINI.md` monolíticos; usar
  `context.fileName` apontando para `AGENTS.md` e manter detalhes procedimentais em
  skills.
- **Regras globais de MCP:** usar o objeto `mcp` em `settings.json` para políticas
  globais de servidores MCP em vez de repetir configurações por servidor.

## Fontes

- [Gemini CLI Configuration
  Reference](https://geminicli.com/docs/reference/configuration/)
- [MCP servers with Gemini CLI](https://geminicli.com/docs/tools/mcp-server/)
- [Gemini CLI Commands Reference](https://geminicli.com/docs/reference/commands/)
- [Gemini CLI Extensions and MCP Servers
  (2026)](https://linkly.ai/blog/gemini-cli-extensions-mcp)
