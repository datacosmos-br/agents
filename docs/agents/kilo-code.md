# Kilo Code

<!-- TOC START -->

- [Comportamento e descoberta nativa](#comportamento-e-descoberta-nativa)
- [Como configurar](#como-configurar)
- [Como precisa ser configurado na frota](#como-precisa-ser-configurado-na-frota)
- [Boas práticas (canônicas e de terceiros)](#boas-praticas-canonicas-e-de-terceiros)
- [Fontes](#fontes)

<!-- TOC END -->

## Comportamento e descoberta nativa

- **Instruções raiz:** lê `AGENTS.md` nativamente.
- **Regras e Workflows:** `.kilocode/rules/` (regras customizadas) e
  `.kilocode/workflows/` (workflows repetitivos).
- **Skills:** lê `.kilocode/skills/` e `.agents/skills/`.
- **Custom Modes e Subagentes:** modos nativos (`Architect`, `Ask`, `Debug`,
  `Orchestrator`) e modos/agentes customizados com permissões e conjuntos de ferramentas
  específicos.
- **MCP:** configurado na aba *Agent Behaviour → MCP Servers* ou via arquivo de
  configuração do Kilo; ferramentas MCP recebem namespace `{server}_{tool}`.

## Como configurar

1. **Modos customizados:** restringir ferramentas por modo (ex.: `Architect` sem escrita
   em código de produção).
2. **Skills compartilhadas:** consumir `~/.agents/skills/` publicado pelo AI Hub;
   não duplicar skills em `.kilocode/skills/` ou `.agents/skills/` do projeto.

## Como precisa ser configurado na frota

- Não versionar `.kilo/` ou `.kilocode/` nos repositórios de projeto (mantido fora do
  Git; planos e handoffs vivem em `docs/`).
- Consumir `AGENTS.md` e `~/.agents/skills/` como fonte única.

## Boas práticas (canônicas e de terceiros)

- **Separar planejamento de execução:** usar modo `Architect`/`Ask` antes de
  `Code`/`Orchestrator` em mudanças estruturais.
- **Menor privilégio por modo:** limitar acesso a arquivos sensíveis e comandos
  destrutivos via *Agent Permissions*.

## Fontes

- [Kilo Code — Agents.md](https://kilo.ai/docs/customize/agents-md)
- [Kilo Code — Custom Rules](https://kilo.ai/docs/customize/custom-rules)
- [Kilo Code — Custom Modes](https://kilo.ai/docs/customize/custom-modes)
- [Kilo Code — Workflows](https://kilo.ai/docs/customize/workflows)
