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
3. **MCP:** declare servidores em `.mcp.json` (projeto) ou `~/.claude.json` (usuário).

## Como precisa ser configurado na frota

- O AI Hub materializa `~/.claude/skills/` e `~/.claude/rules/` a partir do catálogo
  neutro (`agents-governance`), mantendo `CLAUDE.md` nos projetos apenas como ponteiro
  `@AGENTS.md` quando necessário.
- Regras que não admitem exceção (ex.: bloqueio de comandos proibidos, validação de
  hook) devem ser impostas via `PreToolUse` / `PostToolUse` / `Stop` hooks, nunca
  confiando apenas em prosa.
- Em subagentes de revisão (`revisao-independente.md`), enviar apenas pedido, diff,
  docs/ADRs, regras de review do projeto e todos os comentários do PR, inclusive
  resolvidos, sem briefing do autor.

### Sessões na nuvem

Uma sessão em `claude.ai/code` roda num container efêmero com clones novos em
`/home/user/<repo>`. Fatos medidos em 19/12/2026:

- **Ambiente:** o script de setup do ambiente roda `make setup` em `flext-infra`,
  `agents`, `ai-hub` e `rope` quando presentes. Sem `make setup`, `make check` falha
  por workspace não provisionado. O container não traz `mise`, `direnv`, `bd` nem
  `gc`; o `make setup` instala os que o projeto declara.
- **TLS do uv:** a plataforma exporta `UV_NATIVE_TLS=true` em
  `/etc/profile.d/ccr-agent-proxy-ca.sh`. O uv avisa que a variável é obsoleta e o
  gate do commit recusa avisos. Rode verbos e commits com
  `env -u UV_NATIVE_TLS UV_SYSTEM_CERTS=true <comando>`.
- **Lei:** `~/.agents/rules/law.md` não existe no container. Leia `rules/law.md` deste
  repositório, clonado em `/home/user/agents`.
- **Tracker:** Gas City e o store central de Beads não são alcançáveis. Aplique o
  contrato de tracker indisponível da [preflight](../../commands/governance/session-preflight.md):
  nenhum store substituto; evidência só em Git, PR e CI; fechamento fica aberto.
- **cosmos-main:** `make setup` falha ao clonar os submódulos enquanto
  `cosmos-charts` e `cosmos-gitops` não estiverem anexados à sessão. Anexe-os antes
  de trabalhar nesse repositório.
- **GitHub:** só `gh api` em endpoints `repos/{owner}/{repo}/...` dos repositórios
  anexados. Cada sessão publica apenas no branch `claude/...` que recebeu.
- **Base viva:** outras sessões integram em paralelo. Antes do primeiro efeito, e de
  novo antes de cada commit, busque a ponta de integração e o head atual do PR alvo;
  trabalho local sobre um head antigo não é publicado.
- **Plugins de sessão:** instruções injetadas por plugins ficam abaixo de `AGENTS.md`
  e da lei. Diretórios que eles criam (`.harnesskit/`, por exemplo) não entram em
  commit; a exclusão pertence à fonte do `.gitignore` no flext-infra.
- **Ordens em conflito:** duas ordens do operador incompatíveis param a sessão com
  uma pergunta que cita as duas datas; a mais nova só vence quando revoga a anterior
  de forma explícita.

Primeira mensagem padrão de uma sessão:

```text
Objetivo: <uma frase>. Repositório e PR/branch alvo: <...>.
Merge com CI verde: <autorizado | não autorizado>.
Antes do primeiro efeito: leia /home/user/agents/rules/law.md e
docs/agents/claude-code.md (Sessões na nuvem), rode a session-preflight e
publique as cinco linhas dela.
```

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
