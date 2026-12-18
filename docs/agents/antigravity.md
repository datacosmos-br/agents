# Antigravity

<!-- TOC START -->

- [Comportamento e descoberta nativa](#comportamento-e-descoberta-nativa)
- [Como configurar](#como-configurar)
- [Como precisa ser configurado na frota](#como-precisa-ser-configurado-na-frota)
- [Boas práticas (canônicas e de terceiros)](#boas-praticas-canonicas-e-de-terceiros)
- [Fontes](#fontes)

<!-- TOC END -->

## Comportamento e descoberta nativa

- **Descoberta no workspace:** percorre do CWD até a raiz do repositório (`.git`)
  procurando `AGENTS.md`, `GEMINI.md`, `.agents/` (ou `.agent/`, `_agents/`, `_agent/`),
  `.agents/rules/*.md`, `.agents/rules.json`, `.agents/skills/*/SKILL.md` e
  `.agents/skills.json`.
- **Configuração global:** lê `~/.gemini/config/` e configurações declaradas em
  `skills.json`, `plugins.json`, `hooks.json` e `mcp_config.json`.
- **Precedência:** Workspace (CWD → raiz) > Configurações declaradas no workspace
  (`skills.json`/`plugins.json`) > Global (`~/.gemini/config/`) > Built-in > Global
  declarado.
- **Divulgação progressiva e deduplicação:** skills carregam apenas nome e descrição no
  prompt; regras com `trigger: model_decision` carregam sob demanda, enquanto
  `always_on` carregam sempre. Regras são deduplicadas por caminho resolvido.
- **Superfícies:** CLI (`agy`), IDE/Extensões, App paralelo (com painel auxiliar de
  subagentes, tarefas em background e artefatos) e SDK Python
  (`antigravity-sdk-python`).

## Como configurar

1. **Regras:** usar `.agents/rules/*.md` com `always_on` apenas para invariantes
   universais e `model_decision` para regras contextuais.
2. **Skills e Plugins:** empacotar fluxos multi-passo em
   `.agents/skills/<nome>/SKILL.md` e agrupar conjuntos relacionados em
   `plugins/<nome>/plugin.json`.
3. **Hooks e MCP:** configurar `hooks.json` para eventos determinísticos de ciclo de
   vida e `mcp_config.json` para servidores MCP.

## Como precisa ser configurado na frota

- O Antigravity já lê `.agents/` e `AGENTS.md` nativamente; a projeção `~/.agents/` do
  AI Hub alinha-se diretamente ao seu modelo de descoberta.
- Manter `.agents/` fora do Git nos repositórios consumidores (gerenciado pelo AI Hub),
  deixando apenas `AGENTS.md` versionado no projeto.

## Boas práticas (canônicas e de terceiros)

- **Minimizar `always_on`:** reservar `always_on` para regras curtas e inegociáveis;
  mover procedimentos para skills (`SKILL.md`) e referências.
- **Subagentes especializados:** delegar pesquisas extensas e automação de browser ao
  subagente apropriado para preservar a janela principal.
- **Verificação antes de encerrar:** sempre validar mudanças com comando executável e
  evidência no mesmo turno.

## Fontes

- [Antigravity Docs — Getting
  Started](https://antigravity.google/docs/getting-started.md)
- [Antigravity Docs — Rules, Skills, Hooks, Plugins,
  MCP](https://antigravity.google/llms.txt)
- Skill interna `agy-customizations`
  (`/opt/antigravity/builtin/skills/agy-customizations`)
