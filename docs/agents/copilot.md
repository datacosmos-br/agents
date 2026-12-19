# GitHub Copilot

<!-- TOC START -->

- [Comportamento e descoberta nativa](#comportamento-e-descoberta-nativa)
- [Como configurar](#como-configurar)
- [Como precisa ser configurado na frota](#como-precisa-ser-configurado-na-frota)
- [Boas práticas (canônicas e de terceiros)](#boas-praticas-canonicas-e-de-terceiros)
- [Fontes](#fontes)

<!-- TOC END -->

## Comportamento e descoberta nativa

- **Instruções raiz:** lê `.github/copilot-instructions.md` e `AGENTS.md` (descoberta
  por arquivo subindo até a raiz do repositório no Copilot CLI e Cloud Agent; também lê
  `CLAUDE.md` no CLI).
- **Instruções por caminho:** `.github/instructions/**/*.instructions.md` com
  frontmatter `applyTo`.
- **Prompt files:** `.github/prompts/*.prompt.md` (modelos reutilizáveis com variáveis
  de entrada).
- **Skills:** skills de projeto em `.github/skills/`, `.claude/skills/` ou
  `.agents/skills/`; skills pessoais em `~/.copilot/skills/` ou `~/.agents/skills/`.
- **Agentes customizados:** `.github/agents/*.agent.md`.

## Como configurar

1. **Instruções:** usar `AGENTS.md` na raiz para compatibilidade multi-agente e
   `.github/instructions/*.instructions.md` apenas para regras específicas do Copilot.
2. **Skills:** publicar skills portáveis em `~/.copilot/skills/` (ou linkar para
   `~/.agents/skills/`).
3. **Cloud Agent:** garantir que `.github/copilot-instructions.md` ou `AGENTS.md`
   documente os comandos exatos de build e teste do repositório.

## Como precisa ser configurado na frota

- Nos projetos da frota, `AGENTS.md` é a raiz única; não propagar `.github/skills/`,
  `.github/agents/` ou `.github/instructions/` gerenciados para dentro dos repositórios
  (`config/codegen.yaml` os mantém no `.gitignore`).
- No home do usuário (`~/.copilot/skills/`), o AI Hub deve publicar apenas a partir da
  raiz compartilhada, sem cópias órfãs sem `aihub.managed-by`.

## Boas práticas (canônicas e de terceiros)

- **Começar mínimo:** iniciar com `AGENTS.md` / `copilot-instructions.md` enxuto e
  adicionar custom agents e skills apenas para fluxos repetitivos (Zenn 2026).
- **Instruções específicas para o Cloud Agent:** documentar dependências e comandos de
  verificação que rodam sem interação humana.

## Fontes

- [Adding repository custom instructions for GitHub
  Copilot](https://docs.github.com/copilot/customizing-copilot/adding-repository-custom-instructions-for-github-copilot)
- [Copilot customization cheat
  sheet](https://docs.github.com/en/copilot/reference/customization-cheat-sheet)
- [Agent skills — GitHub
  Docs](https://docs.github.com/en/copilot/concepts/customizations/agent-skills)
- [Best practices for using GitHub Copilot to work on
  tasks](https://docs.github.com/copilot/how-tos/agents/copilot-coding-agent/best-practices-for-using-copilot-to-work-on-tasks)
