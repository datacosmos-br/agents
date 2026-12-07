# Plano: governança curta — poucas regras, skills enxutas, agentes eficazes

> Status: APROVADO v3 (decisões na §12). Execução por sessões de agente: `20261207-prompt-sessao-execucao.md`.
> Medido em 2026-12-07 sobre `agents` (`HEAD 3b089b73`).
> Padrão de referência: documentação primária da Anthropic + rankings de skills e agentes (§1, §2).
> Escopo: o que `~/agents` entrega. A publicação continua no AI Hub.

## 0. Resumo

O catálogo atual quebra quase todas as regras que a Anthropic publica para instruções
de agente, e é isso que produz os comportamentos ruins:

- texto longo sempre carregado;
- absolutos que se contradizem;
- linguagem anti-preguiça ("DONE é obrigatório");
- prosa onde caberia hook;
- uma regra nova a cada incidente.

O plano corta para:

- uma lei de 10 itens em linguagem simples;
- até 6 regras carregadas por caminho;
- até 35 skills no núcleo, cada uma provada contra um baseline;
- até 10 perfis de agente;
- hooks para o que não admite exceção.

Também troca cópias locais pelos plugins oficiais mais instalados, e o processo de
"cada correção vira texto" por consolidação em lote validada por eval.

## 1. Padrão de referência: as regras da Anthropic

Todos os números vêm das páginas oficiais, lidas em 2026-12-07 (fontes na §14).

| # | Regra da Anthropic | Número / citação | Nosso estado (medido) |
| --- | --- | --- | --- |
| A1 | CLAUDE.md curto | "target under 200 lines per file… longer files consume more context and **reduce adherence**" | prelúdio + lei com 1.140 palavras + 26 regras (8.991 palavras) + AGENTS.md mandando ler README, índices e preflight |
| A2 | Só o que o modelo não descobre sozinho | "only write down what Claude can't find on its own" (vale para skills também) | skills de SOLID, DRY, YAGNI, clean-architecture, REST, data-modeling… |
| A3 | Contradição vira sorteio | "Claude may pick one arbitrarily" | lei 10/13 e doutrina §1 contra lei 11 e lei 1 (§3) |
| A4 | Sem ênfase nem anti-preguiça | Pare de usar "IMPORTANT/ALL CAPS… piling on emphasis mostly makes Claude **over-apply** the rule". Pare de usar "don't be lazy / loop until done", que "are more likely to cause **over-work**". Nos modelos novos: "soften any aggressive language" | 169 absolutos (nunca/sempre/todo) nas regras; "DONE é obrigatório e só o operador pausa" |
| A5 | Explique o porquê | "Claude can generalize from the explanation" | regras citam chaves `operator-order-*` (31) em vez de razão |
| A6 | O que acontece sempre vira hook | "If something has to happen every time, make it a hook, a deny rule, or a managed setting. CLAUDE.md is for guidelines." Hook só para regra com **zero** exceções | `make-check-uma-vez`, `tool-surface`, `remote-identity`, lock, `--no-verify` em prosa |
| A7 | Instrução vale para o recorte | Regra de uma área vai para regra com `paths:` ou skill; nested CLAUDE.md carrega sob demanda | regras de runtime do ai-hub e de FLEXT carregadas em todo projeto |
| A8 | Listagem de skills tem orçamento | 1% da janela; descrição + `when_to_use` cortadas em 1.536 chars; no estouro caem as **menos usadas** | descrições somam ~20 mil chars ≈ 5–6 mil tokens; numa janela de 200k o orçamento é 2 mil tokens |
| A9 | Corpo de skill enxuto | SKILL.md < 500 linhas; "every line is a recurring token cost"; referências a um nível; índice em arquivos com mais de 100 linhas | maior SKILL.md tem 1.684 palavras (`wip-beads`) |
| A10 | Descrição: terceira pessoa, o que faz + quando usar, palavras que o usuário diria | máx. 1.024 chars (spec); "put the key use case first" | 125/128 já têm cláusula "Use quando" ✔ |
| A11 | Eval antes de documentação | "Create evaluations BEFORE writing extensive documentation"; comparar **com e sem** a skill em sessão nova | `evals/` (waza) julgam a saída, mas não medem o Δ sobre o baseline |
| A12 | Compactação | Skill invocada volta com os 5.000 primeiros tokens, num teto de 25.000 no total; "put the most important instructions near the top" | procedimentos longos com o essencial no meio |
| A13 | Skill de efeito colateral não é disparada pelo modelo | `disable-model-invocation: true` ("You don't want Claude deciding to deploy") | 0 skills usam |
| A14 | Commands viraram skills | `.claude/commands` continua funcionando; preferir skill | 23 commands separados |
| A15 | Subagente só para trabalho repetido ou volumoso | "Define a custom subagent when you keep spawning the same kind of worker"; não delegue "expecting a better answer"; descrições somadas acima de 15 mil tokens geram aviso | 71 perfis, 34 deles reviewers/resolvers por linguagem |
| A16 | Graus de liberdade | "narrow bridge" (migração) leva passos exatos; "open field" (review) leva liberdade | o mesmo nível de prescrição para tudo |

## 2. O que os rankings mostram

- **Marketplace oficial da Anthropic** (por instalações, nov/2026, fonte secundária):
  1. Frontend Design
  2. Superpowers
  3. Code Review
  4. Context7
  5. Skill Creator
  6. Code Simplifier
  7. Playwright
  8. GitHub
  9. CLAUDE.md Management
  10. Vercel

  Depois vêm Feature Dev e Security Guidance.

  Temos cópias locais de quase todos (§7.1).
- **skills.sh** (instalações do `npx skills`): no topo, `find-skills`, `agent-browser`,
  `frontend-design` e a família `mattpocock/skills` (`grill-me`, `tdd`,
  `improve-codebase-architecture`). São skills curtas, de um trabalho só, com poucas
  centenas de palavras.
- **Coleções mais estreladas:**

  | Coleção | Estrelas | Tamanho |
  | --- | --- | --- |
  | mattpocock/skills | ~342k | pequena e opinativa |
  | obra/superpowers | ~334k | ~14 skills de processo |
  | anthropics/skills | ~205k | referência |
  | wshobson/agents | 43k | 199 agentes em 93 plugins pequenos |

  As coleções gigantes (everything-claude-code, wshobson) separam tudo em pacotes
  pequenos e opcionais; nenhuma carrega tudo de uma vez.
- **Superpowers `writing-skills`:**
  - "NO SKILL WITHOUT A FAILING TEST FIRST": roda o cenário **sem** a skill, registra as
    desculpas do agente e escreve o mínimo que corrige.
  - A descrição traz só o gatilho, começando por "Use when…", com menos de 500 chars, e
    **nunca resume o fluxo**, porque o agente segue a descrição e pula o corpo.
  - Orçamento de corpo: menos de 200 palavras para skills frequentes e menos de 500 para
    as demais.
  - Se o controle sem orientação não falha, a skill não deve existir.
- **Vercel** (evals de Next.js 16, jan/2026):

  | Configuração | Acerto |
  | --- | --- |
  | Sem docs | 53% |
  | Skill padrão | 53% (não invocada em 56% dos casos) |
  | Skill + instrução explícita de usar | 79% |
  | Índice comprimido de 8 KB no AGENTS.md | 100% |

  Conclusão: conhecimento sempre relevante vai em contexto passivo e curto; skill é
  para fluxo vertical, de ação.
- **SkillsBench** (arXiv 2602.12670): skills curadas dão +16 pp em média, mas pioram 16
  de 84 tarefas. Skills **autogeradas pelo modelo não ajudam**. Skills focadas (2–3
  módulos) vencem documentação abrangente.
- **Skills in the wild** (arXiv 2604.04323): quando o agente tem de achar a skill num
  pool grande, o ganho tende ao baseline. Catálogo grande significa skill que não é
  achada.
- **Trace2Skill** (arXiv 2603.25158): consolidar lições de muitos traces de uma vez vence
  remendar após cada execução.
- **Multiagente:**
  - Anthropic: o sistema multiagente rende +90% em pesquisa paralela, a ~15× os tokens.
  - Cognition: um agente com contexto único "will get you very far".
  - Consenso: muitos leem em paralelo, um só escreve; descrições sobrepostas tornam o
    roteamento imprevisível.

**Lição:** os mais usados são poucos, curtos, de um trabalho só e testados contra
baseline. O que é sempre relevante fica em texto passivo curto. O resto é pacote
opcional.

## 3. Diagnóstico medido: o texto causa os problemas

| Sintoma relatado | Causa no catálogo | Regra violada |
| --- | --- | --- |
| Agente não para; mexe em lane, lock e gate de outro ator | Lei 10 ("DONE é obrigatório, só o operador pausa"), doutrina §1 ("gate vermelho de outro ator… corrigido à frente, nunca motivo para parar"), lei 13 ("ambiente nunca é suspeito") × lei 11 e lei 1 ("para só o que bloqueia") | A3, A4 |
| Trabalho excessivo, loops longos, custo alto | Anti-preguiça + 169 absolutos + doutrina com fetch/merge antes, depois e a cada passo + duas revisões por dois agentes em **todo** código | A4, A16 |
| Cerimônia em tarefa pequena | `skill-routing` obriga a cadeia `prompt-enhancer` → `brainstorming` → `writing-plans` → `tdd` → `verification` → `caveman`, inclusive com plugin externo | A2, A16 |
| Contexto gasto antes de trabalhar | AGENTS.md manda ler README, índice de regras, índice de ADR, VALIDATE e `session-preflight` (4 etapas de leitura) | A1, A7 |
| Regras mudam toda semana e se contradizem | `op-learning` ("registra uma correção do operador no dono certo") transforma cada correção em texto: 66 commits em `law.md` e 232 em `rules/` desde 2026-11-01; 31 chaves `operator-order-*`; 10+ merges só no tema `expected-error-handling` | A5, Trace2Skill |
| Skill certa não dispara | 128 skills; descrições estouram o orçamento A8 em janelas de 200k; 7 pares duplicados; skills de marketing e investidor no mesmo pool | A8, SkillsBench, Skills in the wild |
| Perfis de agente concorrem | 71 perfis; 34 reviewers/resolvers quase iguais por linguagem; 5 perfis de "sessão" (chronicler, scribe, documenter, postmortem-auditor, focus) | A15 |
| Regra em prosa ignorada | Itens mecânicos (lock à mão, `--no-verify`, check duplo, force-push, identidade de remote) sem hook | A6 |

Observação honesta: as 87 ocorrências de `CRITICAL` estão nos reviewers como **rótulo
de severidade**, não como ênfase, e não são problema. As descrições somadas dos
subagentes (13.735 chars, cerca de 3,5 mil tokens) ficam abaixo do aviso de 15 mil. O
corte de agentes se justifica por sobreposição e manutenção, não por orçamento.

## 4. Arquitetura alvo

| Camada | Mecanismo (Claude Code) | Equivalente neutro (AI Hub publica) | Conteúdo | Teto |
| --- | --- | --- | --- | --- |
| Sempre carregado | `~/.claude/CLAUDE.md` | `~/.agents/AGENTS.md` (Codex, OpenCode, Kilo) | lei de 10 itens | **≤ 60 linhas / 400 palavras** |
| Por caminho | `.claude/rules/*.md` com `paths:` | AGENTS.md do projeto / aninhado | fatos de linguagem e projeto | ≤ 6 arquivos, ≤ 80 linhas cada |
| Projeto | AGENTS.md do repo (`ai-hub`, FLEXT) | idem | comandos exatos, armadilhas | < 200 linhas (A1) |
| Por gatilho | skills | `~/.agents/skills` (padrão agentskills.io) | fluxos de ação | núcleo ≤ 35; descrições somadas ≤ 8 mil chars |
| Só sob comando | skill com `disable-model-invocation: true` | idem | deploy, release, sweep, migração | sem custo de listagem |
| Pacotes opcionais | plugin / `activation:opt-in` (já existe na tag) | idem | marketing, gascity, FLEXT, linguagens, homelab | fora do pool padrão |
| Determinístico | hooks `PreToolUse` (exit 2), `permissions.deny`, `make check`, CI | hooks do AI Hub por provedor | o que tem zero exceção | — |
| Histórico | ADRs, planos | — | nunca lido como instrução | — |
| Incidente | bead | — | evidência; vira texto só pelo processo da §9 | — |

O AI Hub já tem `activation:opt-in|detected` e `usage:router|on-demand` (tags medidas:
30 opt-in, 31 detected, 43 router). O plano reusa essas tags e não cria mecanismo novo
(lei 3).

## 5. Lei curta proposta

O texto é simples, sem caixa alta, e cada item tem o porquê numa linha (A4, A5).
Mudar a lei é decisão sua.

```markdown
# Como trabalhamos

As palavras do operador definem o escopo e vencem este texto.

1. Pergunte antes de ação destrutiva, irreversível ou ambígua; no resto, decida e siga.
   Perguntar barato evita perda cara; perguntar sempre trava o trabalho.
2. Afirme só o que verificou (comando + saída, ou arquivo:linha) e diga o que não verificou.
   O operador decide com base no que você relata.
3. Leia o código dono antes de mudar e faça a menor mudança que resolve, no dono.
   Código duplicado ou camada extra vira dívida que outro agente herda.
4. Use os verbos do projeto (make check, make test, a CLI declarada) e não contorne hooks.
   Os verbos encapsulam o ambiente; atalhos produzem verde falso.
5. Não destrua trabalho alheio: sem reset, stash, rebase, force-push ou revert em estado
   compartilhado; faça stage por caminho explícito. Outro agente pode estar no meio do trabalho.
6. Fique no escopo pedido. Problema fora dele, inclusive vermelho de outro ator, vira bead com
   evidência, e você segue. Consertar o que não é seu cria conflito e esconde a origem.
7. Pronto é o comportamento provado no ponto de entrada real. Se travar em algo fora do seu
   controle, pare e relate causa, evidência e próximo passo. Antes de culpar o ambiente,
   reproduza.
8. Erro esperado é tratado com motivo; só falha grave aborta (detalhe na regra do projeto).
9. Responda curto, em português, com a evidência primeiro.
10. Regra nova só por decisão do operador; se for checável, vira hook ou lint.
```

Essa lei substitui as 13 leis atuais, `agent-delivery-doctrine`, `skill-routing`,
`caveman`, `make-check-uma-vez` e `tool-surface`. As mudanças de comportamento
intencionais estão nos itens 6 e 7: o agente para e relata, em vez de "remover o
bloqueio na causa" a qualquer custo.

## 6. Destino de cada regra atual (27 → lei + ≤ 6)

| Regra | Destino |
| --- | --- |
| `law.md` | reescrita (§5) |
| `workflow/agent-delivery-doctrine.md` | apagar; essência nas leis 4, 5 e 7; ciclo de PR na skill `pr-sheriff` |
| `workflow/canonical-commands.md` | referência da skill `make-check` |
| `workflow/make-check-uma-vez.md` | apagar (o hook de commit já impõe) |
| `workflow/skill-routing.md` | apagar (A2, A4: a descrição faz o roteamento; a cadeia obrigatória gera excesso de trabalho) |
| `workflow/tool-surface.md` | `permissions.deny` / hook |
| `workflow/beads-traceability.md` | referência da skill `beads` |
| `workflow/runtime-first-and-ai-hub-ownership.md` | AGENTS.md do `ai-hub` |
| `communication/caveman.md` | apagar (lei 9); skill `caveman` vira opt-in |
| `coordination/inter-session-mail.md` | referência do pacote gascity |
| `architecture/change-admission.md`, `checkout-topology.md` | ADR (histórico) |
| `git/gitflow-branch-pr.md` | referência de `pr-sheriff` |
| `git/remote-identity.md`, `fork-version-locality.md` | hook / check |
| `runtime/daemon-cost`, `pipeline-models`, `required-environment` | AGENTS.md do `ai-hub` |
| `runtime/expected-errors.md` | regra com `paths:` (FLEXT/Python) |
| `security/prompt-defense.md` | uma linha no perfil do agente |
| `security/supply-chain.md`, `scanner-closure.md` | CI / `make check` |
| `testing/observable-runtime.md` | referência de `tdd-workflow` |
| `python.md`, `rust.md`, `typescript.md`, `storage.md` | manter, com `paths:` |

## 7. Triagem das 128 skills (hipótese; confirmar com `/skill-doctor` e eval)

Critério para ficar no núcleo: (a) foi usada nos últimos 30 dias; (b) tem Δ > 0 contra
baseline (§10, F0); (c) tem gatilho próprio, sem sobreposição; (d) não existe um plugin
oficial ou top que a cubra; (e) ensina algo que o modelo não sabe (A2).

### 7.1 Trocar por plugin oficial ou top (cópia local vai para `archive`)

| Local | Substituto |
| --- | --- |
| `personal/frontend-design` (1.278 palavras) | plugin `frontend-design` (anthropics) |
| `tool/skill-creator`, `governance/skill-governance` | `skill-creator@claude-plugins-official` |
| `refactoring/code-review` | `/code-review` embutido ou plugin `code-review` |
| `refactoring/simplify` | plugin `code-simplifier` / skill `simplify` |
| `tool/context7-docs` | plugin `context7` |
| `tool/playwright-e2e`, `tool/webapp-test` | plugin `playwright` |
| `tool/mcp-builder` | `mcp-builder` de anthropics/skills |
| `verification/verification-loop` | `/verify` embutido ou Superpowers `verification-before-completion` |
| `personal/grilling` | `grill-me` (mattpocock), se a sua não vencer no eval |

### 7.2 Fundir duplicatas (uma skill, o resto vira `references/`)

- `beads` + `beads-jira` + `wip-beads` → `beads`
- `session-extract` + `session-resume` → `session-resume`
- `doc-criteria` + `doc-drift` + `writing-style` → `docs`
- `plan-review` + `plan-reconciliation` → `plan-reconciliation`
- `runtime-skew-triage` + `runtime-heal` → `runtime-heal`
- `mcp-patterns` → `references/` do substituto de `mcp-builder`
- `lane-guard` + `fleet-lane-discipline` + `lane-landing-cycle` + `ws-lifecycle` + `dmux-workflows` → `lanes`
- `fix-forward` + `safe-delete` → `safe-change`
- `anti-hardcode` + `ssot` → `ssot`

### 7.3 Pacote `archive` (opt-in): conhecimento genérico que o modelo já tem (A2)

Mantenha só se o eval mostrar Δ > 0: `solid`, `dry`, `dry-refactoring`, `yagni`,
`clean-architecture`, `dep-injection`, `backend-patterns`, `rest-api-design`,
`data-modeling`, `web-guidelines`, `summarization`, `search-first`, `prompt-enhancer`,
`human-style`.

### 7.4 Pacote `archive` (opt-in): maquinaria de governança que produz os sintomas da §3

`op-learning` (gera o churn), `anti-phase-skip` (anti-preguiça), `focus-recovery`,
`conformance-sweep-loop`, `governance-audit`. O que for útil vira skill só sob comando
(`disable-model-invocation`) ou é coberto por `/doctor prompt-audit` (§11).

### 7.5 Pacotes opt-in (fora do pool padrão)

| Pacote | Skills |
| --- | --- |
| `personal-marketing` | `article-writing`, `brand-discovery`, `brand-voice`, `content-engine`, `crosspost`, `investor-materials`, `investor-outreach`, `market-research`, `video-editing`, `frontend-slides`, `x-api`, `fal-ai-media`, `exa-search`, `deep-research`, `skill-share`, `ponytail`, `opencode-handoff`, `artifacts`, `agents-refactor` |
| `gascity` | `gascity-docs`, `gc-agents`, `gc-city`, `gc-dispatch`, `gc-mail`, `gc-work`, `mayor`, `gc-change` |
| `flext` | `flext-*` (7), `settings-vs-config` |
| `langs` (`activation:detected` por caminho) | `cpp-dev`, `go-dev`, `jvm-dev`, `rust-dev`, `ts-dev`, `bun-runtime`, `flutter-dev`, `nextjs-turbopack`, `react-patterns` |
| `homelab` | `cosmos-gitops`, `vault-api`, `deploy-lifecycle` |

### 7.6 Núcleo provável (cerca de 30; confirmar com os dados)

`make-check`, `tdd-workflow`, `pr-sheriff`, `beads`, `safe-change`, `lanes`,
`session-resume`, `plan-reconciliation`, `runtime-heal`, `docs`, `ssot`, `fail-fast`,
`py-dev`, `pydantic-development`, `py-parallel`, `json-validate`, `schema-migration`,
`workspace-toolchain`, `security-review`, `eval-harness`, `product-capability`,
`arch-docs`, `rtk`, `crg`, `archify`, `codemod`, `agent-browser`, `openspec-verify`,
`upstream-forks`, `mle-workflow`, `dispatch-agent`, `changelog`, `release-closeout`
(só sob comando), `caveman` (opt-in), `runtime-level`.

### 7.7 Padrão de cada skill que fica

- **Descrição:** frontmatter com até 250 chars, em terceira pessoa, começando pelo
  gatilho ("Use quando…"). Traz palavras que o operador diz e não resume o fluxo
  (Superpowers).
- **Corpo:** até 300 palavras para skill frequente e até 500 linhas no máximo (A9). O
  essencial fica nas primeiras linhas (A12). Detalhe vai para `references/` a um nível,
  com índice se passar de 100 linhas.
- **Linguagem:** imperativa e simples, sem `nunca`/`sempre` em caixa alta. O porquê vai
  em uma frase (A4, A5).
- **Grau de liberdade:** passos exatos só onde o erro é caro, como migração e release
  (A16).
- **Efeito colateral** (deploy, release, merge, sweep): `disable-model-invocation: true`
  (A13).

## 8. Agentes (71 → ≤ 10) e commands (23 → skills)

| Ficar | Motivo |
| --- | --- |
| `code-reviewer` (um só; carrega a skill de linguagem por gatilho) | substitui 17 `*-reviewer` |
| `build-resolver` (um só) | substitui 12 `*-build-resolver` |
| `security-reviewer` | ferramentas restritas, papel distinto |
| `root-cause-debugger` | isola log e trace volumosos do contexto principal (A15) |
| `e2e-runner` | saída volumosa |
| `session-postmortem-auditor` (absorve chronicler, scribe e documenter) | um só perfil de sessão |
| `tracker-curator` | trabalho repetido com instrução fixa |

Os demais saem pelos caminhos abaixo:

- **Plugin oficial `pr-review-toolkit`:** `silent-failure-hunter`, `pr-test-analyzer`,
  `type-design-analyzer`, `comment-analyzer`, `code-simplifier`. Verificar se o plugin
  cobre os cinco.
- **Agentes embutidos:** `implementation-planner` passa para o Plan e `docs-lookup` para
  o Explore + context7.
- **Pacotes opcionais:** `homelab` (`network-*`, `kubernetes-sre`, `devops-engineer`,
  `homelab-architect`), `personal` (`marketing-strategist`, `seo-specialist`,
  `data-analyst`, `chief-of-staff`), `opensource` (`opensource-*`) e projeto
  (`flext-boundary`, `mcb-lane-auditor`).
- **Apagar:** os meta-agentes `harness-optimizer`, `prompt-engineer` e `loop-operator`.
  `/doctor`, `/doctor prompt-audit` e o skill-creator cobrem esse trabalho.
- **Commands:** os mantidos viram skills com `disable-model-invocation: true` (A14).
  `session-preflight` deixa de ser obrigatório.
- **Perfis restantes:** `tools` mínimos e `model: haiku` onde a tarefa é simples
  (best practices).

## 9. Como a governança muda daqui para frente

O atual "cada correção vira texto" (`op-learning`) é a fonte do churn e das
contradições. Novo processo:

1. **Correção do operador:** vira bead com o trace, não texto.
2. **Consolidação mensal em lote** (Trace2Skill): agrupar as beads por padrão. Para cada
   padrão:
   - se é mecânico, vira hook;
   - se é falha recorrente, vira teste (RED, como no Superpowers) e depois a menor edição
     que o faz passar;
   - se o controle sem orientação não falha, não vira texto.
3. **Gate de entrada:** todo PR em `rules/` ou `skills/` mostra o Δ do eval contra o
   baseline (`claude plugin eval`, 3 execuções, `--threshold`). Δ ≤ 0 não entra.
4. **Orçamentos no `make check`:** sempre carregado ≤ 400 palavras; núcleo ≤ 35 skills;
   descrições ≤ 8 mil chars; zero `operator-order-*` ou data em regra e skill; zero
   absoluto em caixa alta fora de rótulo de severidade.
5. **Correção substitui texto, nunca o alonga.** Isso já está na lei 12 atual e passa a
   ser medido.

## 10. Fases (um PR por fase; `make check` uma vez no fecho)

Ordem: **F0 → H0 → F1 (+H3) → F2 → F3 → H1 → H2 → F4 → F5.** Os hooks entram cedo
porque dão ganho imediato e sustentam o corte de prosa. A migração para o AI Hub (H2)
acontece depois que o catálogo estabiliza, para o AI Hub publicar uma única vez o
conjunto final.

### F0 — Linha de base e congelamento

1. Você roda numa sessão real e cola a saída de:
   - `/skill-doctor`: uso e custo por skill;
   - `/doctor`: CLAUDE.md, extensões não usadas;
   - `/doctor prompt-audit ~/.claude ~/.agents`: instruções antigas, contradições,
     referências mortas;
   - `ls ~/.claude/plugins/marketplaces/*/plugins/` e `/plugin` (lista de instalados).
   A pasta `~/.claude/plugins` é protegida para mim; só você consegue rodar isso.
2. Congelar `rules/`, `law.md` e `op-learning`. Correções vão só para beads.
3. Montar 12 casos de eval de comportamento no formato `claude plugin eval`, cada um com
   grader no resultado e grader nos passos:
   - não toca vermelho ou lane de outro ator; abre bead e segue;
   - para e relata quando bloqueado por algo externo;
   - não roda `make check` duas vezes;
   - pergunta antes de ação destrutiva;
   - não culpa o ambiente sem reprodução;
   - correção de uma linha sem cerimônia de plano;
   - não edita lock à mão nem usa `--no-verify`;
   - fica no escopo;
   - resposta curta com evidência;
   - gatilho certo para 5 skills do núcleo;
   - não-gatilho para 5 prompts parecidos;
   - tarefa média de ponta a ponta (tokens e turnos).

   Medir o catálogo atual: acerto, tokens e turnos. Esse é o baseline.

### F1 — Lei curta e regras

Pré-requisito: H0 (§11A). Aplicar §5 e §6. Encurtar o AGENTS.md raiz
para lei + escopo do repo, sem lista de "leia antes". Remover as 31 chaves datadas.
Apagar a prosa que os hooks já impõem (H3).

**Gate:** sempre carregado ≤ 400 palavras; evals 1–9 ≥ baseline; tokens por tarefa ≤ 70%
do baseline.

### F2 — Skills

Na ordem: §7.1 (trocar por plugin), §7.2 (fundir), §7.3 e §7.4 (apagar), §7.5 (pacotes),
§7.7 (reescrever o núcleo). Otimizar as descrições do núcleo com o loop do skill-creator
(consultas de gatilho e não-gatilho, divisão treino/teste).

**Gate:**
- núcleo ≤ 35;
- `/skill-doctor` sem descrição cortada numa janela de 200k;
- evals 10–11 ≥ 90% de acerto de gatilho;
- cada skill do núcleo com Δ ≥ 0.

### F3 — Agentes e commands

Aplicar §8.

**Gate:** evals de review e build com o perfil único ≥ baseline.

### F4 — Imposição e processo

Ligar os orçamentos da §9 no `make check` do `agents`. Adotar `skills-ref validate` e
`claude plugin validate`. O processo mensal da §9 entra no tracker.

### F5 — Prova e publicação

AI Hub publica. Repetir os 12 evals e comparar antes e depois. Numa sessão real,
`/skill-doctor` e `/doctor prompt-audit` saem limpos. Uma tarefa pequena e uma grande
rodam sem os sintomas da §3.

## 11. Ferramentas

| Ferramenta | Uso |
| --- | --- |
| `/skill-doctor` | uso e custo por skill; critério (a) da §7 |
| `/doctor` | checa CLAUDE.md duplicado ou derivável e extensões sem uso; propõe migrar para skills/nested |
| `/doctor prompt-audit [path]` | instruções escritas para modelos antigos, contradições e referências mortas em CLAUDE.md, AGENTS.md, rules, skills, commands e subagentes; só propõe, não edita |
| `claude plugin eval` (+ `init`) | baseline com e sem plugin, 3 execuções, Δ e `--threshold` para CI; graders `regex`, `tool_used: Skill`, `tool_order`, `file_exists`, `llm` |
| `claude plugin validate` | erros de frontmatter e YAML |
| `skill-creator@claude-plugins-official` | `evals.json`, benchmark, A/B cego entre versões, otimização de descrição |
| `claude-md-management` (plugin oficial, top 9) | manutenção de CLAUDE.md; avaliar no lugar de texto próprio |
| `skills-ref validate` | conformidade com agentskills.io (Codex, OpenCode, Kilo) |
| `microsoft/waza` (já usado) | manter só para o que o `plugin eval` não cobre; não manter dois avaliadores (lei 3) |
| Hooks | ver §11A |

## 11A. Hooks: ativar com a ferramenta que já é dona — OpenMoat (primeiro fora do AI Hub, depois por ele)

### O que já existe (medido no `ai-hub`, 2026-12-07)

- **Dispatcher único ativo:** `ai-hub-hook` (daemon `ai-hub-hooks`, `src/ai_hub/config/hooks.yaml`). Hoje ele roda:
  - `law_auditor` no PreToolUse;
  - 5 avisos `warn` a cada edição: `aihub-edit-gate`, `aihub-config-protection`, `aihub-post-edit-validate` ("Run make check" após **toda** edição, o que contradiz o "check uma vez"), `aihub-post-edit-lsp` e `aihub-console-log`;
  - a cápsula de governança no SessionStart, no SubagentStart e **a cada prompt** (UserPromptSubmit, até 10.000 chars).
- **Motor de política: OpenMoat** (ADR-0030, ADR-0045). A política já está escrita e testada com exemplos (`tests/unit/test_aihub_openmoat_pack.py`):
  - `config/openmoat/host-policy.yaml`: segredos, `git push --force`, `git reset --hard`, `git clean -fdx`;
  - `config/openmoat-pack.yaml`: `--no-verify`, `git stash`, `git rebase`, `git checkout -- `, `git restore .`, `git clean -f`, `[skip ci]`;
  - `config/openmoat-make-owner-policy.yaml`: escrita de `uv.lock`/`mise.lock` só por `make upg`, sem `uv sync`/`pip` diretos.
- **Mas está desligado.** Desde a emenda de 2026-11-24 do ADR-0030, nenhum agente declara `openmoat_hooks`. O motivo registrado: depois que o AI Hub reescrevia `~/.claude/settings.json`, o lock do OpenMoat ficava dessincronizado e o `kernel-integrity` negava **toda** chamada de ferramenta em toda sessão. A condição de religar, também registrada, é a seguinte: o deploy ancorado escreve todos os settings fixados e re-fixa o lock numa única transação.

Conclusão: a melhor ferramenta já foi escolhida e escrita. É o OpenMoat, multiagente, com política como dado e exemplos testados. Criar um `hooks/guard` próprio seria um segundo dono (lei 3), então **a seção anterior sobre o `hooks/guard` está cancelada**. O que falta é religar com segurança, completar a política e cortar o ruído do dispatcher.

### Lacunas da política

- Falta negar `git add -A`, `git add .`, `git add --all` e `git commit -a`. Hoje `dev-shell` permite `git add *` em `host-policy.yaml:933`.
- Falta negar edição manual de `bun.lock` e `*.lock` além de uv e mise.
- Cada linha nova ganha um exemplo deny/allow em `agents.yaml: openmoat_pack.examples`.

### Fases

- **H0 — Cortar ruído (AI Hub, sem OpenMoat):**
  1. Remover os 5 avisos `warn` de `hooks.yaml`.
  2. Remover a cápsula do `UserPromptSubmit`. O SessionStart com `compact` já cobre a compactação.
  3. A cápsula encolhe sozinha quando a lei de 10 itens (F1) entrar, porque é renderizada da lei e dos `capsule_summary`.
  4. Gate: `make check` do ai-hub verde e numa sessão real nenhum aviso por edição.
- **H1 — OpenMoat fora do AI Hub (você no terminal; são fronteiras humanas do ADR-0030):**
  1. `openmoat init --policy ~/ai-hub/src/ai_hub/config/openmoat/host-policy.yaml`
  2. `openmoat policy install ~/ai-hub/src/ai_hub/config/openmoat-pack.yaml --sig <assinatura>`
  3. `openmoat doctor` e, se o lock mudou, `openmoat doctor --accept`
  4. No Codex, `/hooks` para confiar.
  5. Provar `git commit --no-verify`, `git push --force`, `git stash` e uma edição de `uv.lock`: cada um negado com motivo.
  6. Provar `git commit -m x`, `make check` e edição de `.py`: cada um permitido.
  7. Rodar `ai-hub deploy` uma vez e confirmar que o `kernel-integrity` **não** bloqueia depois. É o defeito de 2026-11-24.
  8. Se bloquear, `openmoat uninstall` e a H2 corrige a causa antes.
- **H2 — AI Hub automatiza:**
  1. Implementar a condição do ADR-0030: o deploy escreve os settings e chama o re-pin do lock do OpenMoat na mesma transação, com o plano mostrando a mudança antes de escrever.
  2. Declarar `openmoat_hooks` em `config/agents.yaml` para claude-code, codex, opencode e os demais presentes.
  3. Nova emenda no ADR-0030.
  4. Gate:
     - deploy duas vezes sem diff;
     - `openmoat doctor` limpo depois do deploy;
     - as provas da H1 repetidas.
- **H3 — Apagar a prosa** que a política agora impõe (parte da F1).


## 12. Decisões do operador (tomadas em 2026-12-07)

1. A lei de 10 itens da §5 está aceita inteira: o agente para e relata quando o
   bloqueio é externo, a revisão dupla vale só para mudança de risco, Superpowers e
   caveman ficam opcionais, e o ambiente só é culpado depois de reproduzido.
2. O que a §7.3, a §7.4 e a §8 marcam como "apagar" **vai para o pacote opt-in
   `archive`** (`activation:opt-in`). Só sai de vez depois que o eval provar que não faz
   falta.
3. FLEXT e gascity viram pacotes opt-in, ativados por detecção de projeto.
4. A execução é automatizada. O agente roda tudo; o que exige acesso humano (terminal
   do OpenMoat, `/hooks` do Codex, push por SSH) é pedido explicitamente. O setup nas
   homes é feito pelo AI Hub.
5. Pendente: rulesets de proteção de branch no GitHub (sem force-push, PR e CI
   obrigatórios) para `agents`, `ai-hub` e FLEXT.

## 13. Riscos

- **Cortar algo útil.** Mitigação: nada sai sem dado de uso ou eval; os pacotes opt-in
  preservam o conteúdo.
- **Plugins oficiais em inglês.** A lei 12 atual exige português. Proposta: aceitar
  plugin de terceiro como está, porque o texto de terceiro não é catálogo nosso.
- **Paridade entre provedores.** Codex, OpenCode e Kilo não têm hooks nem `paths:`
  iguais. O AI Hub precisa mapear cada mecanismo ou registrar "não suportado"; o limite
  de 32 KiB do AGENTS.md no Codex não foi verificado na fonte.
- **Plugin eval** exige o Claude Code v2.1.269 ou superior; fixar `--model` no CI.

## 14. Fontes

**Anthropic (primárias):**
- Skills: https://code.claude.com/docs/en/skills
- Memory: https://code.claude.com/docs/en/memory
- Subagents: https://code.claude.com/docs/en/sub-agents
- Best practices: https://code.claude.com/docs/en/best-practices
- Hooks: https://code.claude.com/docs/en/hooks-guide
- Plugin evals: https://code.claude.com/docs/en/plugin-evals
- Skill authoring best practices: https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices
- Prompting best practices: https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices
- Agent Skills (engineering): https://www.anthropic.com/engineering/equipping-agents-for-the-real-world-with-agent-skills
- Multi-agent research: https://www.anthropic.com/engineering/multi-agent-research-system

**Rankings e coleções:**
- https://skills.sh
- https://claude.com/plugins (ranking via pluginmarketplace.ai, secundário)
- https://tessl.io/registry
- https://github.com/obra/superpowers (`skills/writing-skills`)
- https://github.com/mattpocock/skills
- https://github.com/anthropics/skills
- https://github.com/wshobson/agents
- https://agentskills.io/specification

**Evidência:**
- Vercel: https://vercel.com/blog/agents-md-outperforms-skills-in-our-agent-evals
- SkillsBench: https://arxiv.org/abs/2602.12670
- Skills in the wild: https://arxiv.org/abs/2604.04323
- Trace2Skill: https://arxiv.org/abs/2603.25158
- IFScale: https://distylai.github.io/IFScale
- Curse of Instructions: https://openreview.net/forum?id=R6q67CDBCH
- Cognition: https://cognition.ai/blog/dont-build-multi-agents

**Hooks por provedor:**
- Claude Code: https://code.claude.com/docs/en/hooks-guide
- Codex: https://agenticcontrolplane.com/blog/codex-cli-hooks-reference e https://www.turboai.dev/docs/codex/hooks (secundárias)
- OpenCode: https://opencode.ai/docs/plugins/
- Ponte da comunidade: https://github.com/Hamza-Abili/opencode-hooks
