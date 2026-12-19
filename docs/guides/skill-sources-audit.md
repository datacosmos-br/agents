# Auditoria de fontes de skills: ECC e plugins contra o catálogo

<!-- TOC START -->

- [Totais](#totais)
- [Conflitos com a governança (não importar)](#conflitos-com-a-governanca-nao-importar)
- [Lotes priorizados](#lotes-priorizados)
    - [Lote 1: melhorar skills existentes (alto valor)](#lote-1-melhorar-skills-existentes-alto-valor)
    - [Lote 2: lacunas de alto valor (skills novas)](#lote-2-lacunas-de-alto-valor-skills-novas)
    - [Fila seguinte (valor médio)](#fila-seguinte-valor-medio)
- [Limites](#limites)

<!-- TOC END -->

Data: 2026-12-17. Bead: `ag-ewu0`. Escopo: as 336 skills de `~/ECC/skills` e 164
unidades de plugins Claude (superpowers, writing-skills, mattpocock-skills,
zizi-skills, agentic-sdlc, engineering, design-skills, pr-review-toolkit,
token-efficient-work, skill-creator, plugin-dev, management-consulting), comparadas
por intenção com as 142 skills do catálogo.

Vereditos: **duplicata** (o catálogo já cobre), **melhora-existente** (há conteúdo
concreto que falta à skill equivalente), **lacuna-valiosa** (não há equivalente e o
tema é útil ao nosso trabalho), **fora-de-escopo** (domínio sem uso, ferramenta de
terceiro ou conflito com a governança).

## Totais

| Fonte     | Unidades | Melhora |  Lacuna | Duplicata |    Fora |
| --------- | -------: | ------: | ------: | --------: | ------: |
| ECC a–h   |      151 |      10 |      39 |        42 |      60 |
| ECC i–z   |      185 |       8 |      40 |        30 |     107 |
| Plugins   |      164 |      42 |      27 |        22 |      73 |
| **Total** |  **500** |  **60** | **106** |    **94** | **240** |

## Conflitos com a governança (não importar)

- Ordem test-first: `superpowers:test-driven-development`, `mattpocock:tdd`,
  `zizi:tdd-skill` e `agentic-sdlc:implementing-tasks` contrariam `tdd-workflow` e
  ADR-0031.
- Gitflow: `zizi:git-sync`, `superpowers:finishing-a-development-branch`,
  `agentic-sdlc:crafting-commits`, `agentic-sdlc:picking-up-task` e ECC `git-workflow`
  divergem do fluxo `ai-hub wip`.
- `superpowers:using-superpowers` força skill em toda mensagem, contra o roteamento sob
  demanda.
- ECC `benchmark-methodology` usa scorecard fixo, que `market-research` rejeita. ECC
  `continuous-learning-v2` generaliza padrões, contra `op-learning`.
- Personas de voz de `writing-skills` (yoda, shrek e outras) e os verticais (saúde,
  trading, Laravel, Java, Kotlin, Swift, homelab) ficam fora de escopo.

## Lotes priorizados

Cada lote vira um bead filho e um PR. Conteúdo importado é reescrito no padrão da casa,
sem copiar literal e sem referências a `LOCAL.md` ou a ferramentas do ECC.

### Lote 1: melhorar skills existentes (alto valor)

| Destino no catálogo    | Fontes                                                                 | O que entra                                                                                                                  |
| ---------------------- | ---------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------- |
| `security-review`      | zizi:security-and-hardening; ECC agent-security-hardening              | SSRF e TOCTOU, varredura de segredos sem vazamento, prova de controle, contenção de FS e redação de log em runtime de agente |
| `fail-fast`            | pr-review-toolkit:silent-failure-hunter; ECC error-handling            | checklist de severidade de catch e fallback; backoff com jitter e circuit breaker em dependência externa                     |
| `pydantic-development` | pr-review-toolkit:type-design-analyzer                                 | avaliação de invariantes expressos no tipo                                                                                   |
| `code-review`          | mattpocock:code-review; agentic-sdlc:reviewing-code; zizi:code-quality | eixo de conformidade com a spec do bead; triagem de escopo antes da revisão; verificar achado antes de agir                  |
| `execution-plan`       | superpowers:writing-plans; zizi:planning                               | mapa de arquivos, tarefas dimensionadas, registro de decisões e autorrevisão do plano                                        |
| `spec-breakdown`       | mattpocock:to-tickets                                                  | fatia vertical tracer-bullet com arestas de bloqueio                                                                         |
| `dispatch-agent`       | zizi:orchestration; superpowers:subagent-driven-development            | brief decision-complete, timebox, teste de independência e relatório de pendências                                           |
| `agents-refactor`      | mattpocock:writing-for-agents                                          | carga de contexto contra carga cognitiva; ponteiro com gatilho por ramo                                                      |
| `arch-docs`            | engineering:architecture; mattpocock:domain-modeling                   | molde de ADR com opções e consequências; glossário de linguagem ubíqua                                                       |

### Lote 2: lacunas de alto valor (skills novas)

| Skill nova              | Fontes                                                                                                             | Motivo                                                                                                                                         |
| ----------------------- | ------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------- |
| `systematic-debugging`  | superpowers:systematic-debugging; zizi:debugging-and-error-recovery; mattpocock:diagnosing-bugs; engineering:debug | não há depuração geral; laço de reprodução, checagem do instrumento e hipótese falsificável; evidência de runtime antes da correção (ADR-0031) |
| `session-handoff`       | zizi:handoff; zizi:done; mattpocock:handoff                                                                        | encerramento e retomada de sessão com estado em Beads                                                                                          |
| `receiving-code-review` | superpowers:receiving-code-review                                                                                  | verificar o feedback antes de implementar                                                                                                      |
| `token-efficient-work`  | token-efficient-work                                                                                               | sem releitura após sucesso, leitura por intervalo, verificação proporcional ao risco                                                           |
| `incident-postmortem`   | engineering:incident-response; writing-skills:blameless-postmortem                                                 | conduzir incidente e redigir postmortem sem culpa                                                                                              |
| `python-testing`        | ECC python-testing; agentic-sdlc:testing-pytest                                                                    | padrões pytest para o FLEXT, após confirmar o que `py-dev` já cobre                                                                            |
| `mcp-dependency-review` | ECC mcp-dependency-review                                                                                          | revisão estática de config MCP antes de aprovar                                                                                                |
| `loop-design-check`     | ECC loop-design-check                                                                                              | loops de agente sem spinning nem métrica enganada                                                                                              |
| `module-regression`     | ECC module-regression                                                                                              | ledger de dependentes e aceite cruzado no monorepo                                                                                             |
| `database-migrations`   | ECC database-migrations                                                                                            | expand-contract, backfill em lotes e índices concorrentes                                                                                      |

### Fila seguinte (valor médio)

client-deliverables (management-consulting), proposal-writing com matriz de RFP, deep
module design (mattpocock:codebase-design), contract-first, enterprise-agent-ops (kill
switch), config-health, brownfield-retrospective, prompt-caching-strategy,
operator-approval-loop, terraform-patterns e kubernetes-patterns (confirmar uso real
antes).

## Limites

- Equivalência julgada pelo índice do catálogo e por cabeçalhos e corpo nos casos
  decisivos; nem todo corpo foi lido por inteiro.
- Plugins lidos de uma sessão local; não se confirmou que o conteúdo é idêntico entre
  sessões.
- Antes de cada lote, conferir de novo a skill de destino: `py-dev` com pytest e o
  bloqueio de git destrutivo no ai-hub não foram verificados.
