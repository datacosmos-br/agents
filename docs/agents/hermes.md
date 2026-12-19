# Hermes Agent

<!-- TOC START -->

- [Comportamento e descoberta nativa](#comportamento-e-descoberta-nativa)
- [Como configurar](#como-configurar)
- [Como precisa ser configurado na frota](#como-precisa-ser-configurado-na-frota)
- [Boas práticas (canônicas e de terceiros)](#boas-praticas-canonicas-e-de-terceiros)
- [Fontes](#fontes)

<!-- TOC END -->

## Comportamento e descoberta nativa

- **Identidade e sistema:** lê `~/.hermes/SOUL.md` na inicialização e o injeta como
  primeiro bloco do system prompt em toda sessão.
- **Memória persistente:** `~/.hermes/memories/MEMORY.md` e `USER.md` carregam em toda
  nova sessão; o agente os atualiza ao final da sessão e indexa sessões passadas em
  FTS5.
- **Skills e Learning Loop:** compatível com o padrão `agentskills.io`
  (`~/.hermes/skills/`). Possui loop fechado de aprendizado que cria e refina skills via
  `skill_manage` e revisão em background (ativo por padrão).
- **Configuração:** `~/.hermes/config.yaml` (configurações gerais) + `~/.hermes/.env`
  (segredos) + `~/.hermes/auth.json` (OAuth). Gerenciado via `hermes config set KEY
  VAL`, `hermes model` e `hermes config migrate`.
- **Perfis isolados:** `hermes profile create NAME` cria instâncias isoladas sob
  `~/.hermes/` com `config.yaml`, `SOUL.md`, `skills/` e `memories/` próprios.

## Como configurar

1. **CLI de configuração:** usar `hermes config set` (separa automaticamente segredos em
   `.env` e não-segredos em `config.yaml`).
2. **Contexto mínimo para ferramentas:** modelos locais (ex.: Ollama) exigem pelo menos
   64.000 tokens de janela de contexto para uso confiável de ferramentas.
3. **Gate de aprendizado:** revisar ou restringir a escrita automática de
   skills/memórias se o ambiente exigir governança estrita.

## Como precisa ser configurado na frota

- O AI Hub sincroniza `~/.hermes/skills/` a partir do catálogo neutro sem sobrescrever
  `SOUL.md` ou `memories/` do operador.
- Em fluxos governados, desabilitar ou auditar a criação autônoma de skills locais para
  não divergir do catálogo único (`agents-governance`).

## Boas práticas (canônicas e de terceiros)

- **Usar perfis por contexto:** separar perfil pessoal de perfil de trabalho/projeto
  para evitar vazamento de memória entre contextos.
- **Revisar skills auto-geradas:** tratar skills criadas pelo loop de aprendizado como
  rascunhos até validação.

## Fontes

- [NousResearch/hermes-agent](https://github.com/nousresearch/hermes-agent)
- [Hermes Agent Docs — Reference Guide](https://fast.io/resources/hermes-agent-docs/)
- [How Hermes Agent Learns: Memory, Skills, Session Search
  (2026)](https://safeguard.sh/resources/blog/how-hermes-agent-learns-memory-skills-session-search-and-background-review)
- [Hermes Agent Guide
  (2026)](https://www.developersdigest.tech/blog/hermes-agent-guide-2026)
