# Codex CLI

<!-- TOC START -->

- [Comportamento e descoberta nativa](#comportamento-e-descoberta-nativa)
- [Como configurar](#como-configurar)
- [Como precisa ser configurado na frota](#como-precisa-ser-configurado-na-frota)
- [Boas práticas (canônicas e de terceiros)](#boas-praticas-canonicas-e-de-terceiros)
- [Fontes](#fontes)

<!-- TOC END -->

## Comportamento e descoberta nativa

- **Instruções raiz:** lê `AGENTS.md` e `AGENTS.override.md` de forma hierárquica
  (global `~/.codex/AGENTS.md` + diretórios do projeto até a raiz Git). O limite padrão
  combinado é de `32768` bytes (`project_doc_max_bytes` em `config.toml`).
- **Skills:** descobre nativamente `.agents/skills/*/SKILL.md` no projeto e
  `~/.agents/skills/*/SKILL.md` no usuário; suporta invocação explícita com
  `$nome-da-skill`.
- **Subagentes:** configurados em `[agents]` no `config.toml` (ex.: `config_file =
  "./agents/reviewer.toml"`). Subagentes herdam skills do pai e podem desabilitar skills
  específicas via `skills.config`.
- **Hooks:** Codex exige confiança explícita por pasta e por definição de hook
  (`/hooks`); sempre que o comando de um hook muda, o usuário precisa reaprovar.
- **MCP:** declarado na seção `[mcp_servers.<nome>]` em `~/.codex/config.toml` ou
  `.codex/config.toml`.

## Como configurar

1. **Configuração central (`~/.codex/config.toml`):** definir modelo padrão, política de
   sandbox/aprovação, `project_doc_max_bytes` (se o projeto exceder 32 KiB combinados) e
   servidores MCP em `[mcp_servers.*]`.
2. **Perfis e papéis (`[agents]`):** declarar papéis especializados (ex.: revisor)
   apontando para arquivos `.toml` dedicados.
3. **Confiança de projeto:** abrir o repositório e aprovar a pasta e os hooks via
   `/hooks` antes de execuções autônomas.

## Como precisa ser configurado na frota

- O Codex consome `~/.agents/skills/` nativamente — não duplicar skills em
  `~/.codex/skills/` quando a raiz compartilhada `~/.agents/` já estiver publicada pelo
  AI Hub.
- Manter `AGENTS.md` raiz abaixo de 32 KiB para não truncar instruções sem precisar
  elevar `project_doc_max_bytes`.
- Usar `$nome-da-skill` em prompts e handoffs (compatível com a sintaxe de dependência
  `$parent_name` validada em `catalog.py`).

## Boas práticas (canônicas e de terceiros)

- **Instruções hierárquicas aditivas:** arquivos `AGENTS.md` em subdiretórios devem
  adicionar contexto específico do pacote, nunca contradizer a raiz (Munderdifflin
  2026).
- **Três lembretes agênticos (GPT-4.1/Codex):** persistência até resolução completa, uso
  de ferramentas antes de supor e planejamento explícito entre chamadas elevam
  significativamente a taxa de acerto em benchmarks como SWE-bench.
- **Sandbox e aprovação explícita:** manter sandbox ativo por padrão e liberar apenas
  comandos/MCPs necessários.

## Fontes

- [Codex Configuration
  Reference](https://learn.chatgpt.com/docs/config-file/config-reference)
- [Codex Advanced Configuration &
  Hooks](https://learn.chatgpt.com/docs/config-file/config-advanced)
- [Codex Subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents)
- [Codex MCP](https://learn.chatgpt.com/docs/extend/mcp)
- [AGENTS.md Best Practices
  (2026)](https://munderdiffl.in/blog/agents-md-best-practices/)
