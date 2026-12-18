# Plano: governança de agentes enxuta, em português e distribuída por raízes compartilhadas

<!-- TOC START -->

- [0. Estado medido (2026-12-02)](#0-estado-medido-2026-12-02)
    - [Repositórios](#repositorios)
    - [Progresso F0 (runtime sadio)](#progresso-f0-runtime-sadio)
    - [Beads absorvidas (já abertas)](#beads-absorvidas-ja-abertas)
    - [Evidências de duplicação suspeita (a validar)](#evidencias-de-duplicacao-suspeita-a-validar)
    - [Limpeza pendente (F4)](#limpeza-pendente-f4)
    - [Harvest pendente](#harvest-pendente)
- [1. Por que](#1-por-que)
- [2. Arquitetura alvo (todas as fases constroem)](#2-arquitetura-alvo-todas-as-fases-constroem)
- [3. Fases (cada uma alimenta a seguinte)](#3-fases-cada-uma-alimenta-a-seguinte)
    - [F0 — Runtime sadio (destrava todo o resto) — EM ANDAMENTO](#f0-runtime-sadio-destrava-todo-o-resto-em-andamento)
    - [F1 — Conhecer cada agente (insumo das decisões F2–F4)](#f1-conhecer-cada-agente-insumo-das-decisoes-f2f4)
    - [F2 — Catálogo único, em português e sem duplicação (repo agents)](#f2-catalogo-unico-em-portugues-e-sem-duplicacao-repo-agents)
    - [F3 — AI Hub publica por raízes compartilhadas (menos código)](#f3-ai-hub-publica-por-raizes-compartilhadas-menos-codigo)
    - [F4 — Limpeza automática (o lixo não volta)](#f4-limpeza-automatica-o-lixo-nao-volta)
    - [F5 — Fechamento](#f5-fechamento)
- [4. Regras de execução](#4-regras-de-execucao)
- [5. Verificação](#5-verificacao)
- [6. Próximo passo imediato (executar agora)](#6-proximo-passo-imediato-executar-agora)
- [7. Riscos conhecidos](#7-riscos-conhecidos)

<!-- TOC END -->

> Status registrado em 2026-12-02: EM EXECUÇÃO. Revalide o estado antes de retomar.
> Revisão documental: 2026-12-08 · versão 1.1. Medições de host abaixo são históricas;
> runtime, deploy e estado atual das beads não foram revalidados nesta revisão.
> Autor da revisão: Marlon Costa <marlon.costa@datacosmos.com.br> — Datacosmos.
> Donos: agents (catálogo) + ai-hub (publicação). FLEXT fora de escopo.

## 0. Estado medido (2026-12-02)

### Repositórios

- `agents` (`/home/marlonsc/agents`, branch `dev`, limpo): catálogo — 23 rules, 127
    skills (+105 references), 23 commands, 71 perfis, 40 ADRs; quase tudo em inglês.
- `ai-hub` (`/home/marlonsc/ai-hub`, branch `dev`, tip `74cc6ae62`): publica em 10
    homes via renderers em `services/_governance/`; uncommitted changes preservados em
    stash+worktree.
- Homes gerenciadas: `~/.agents/`, `~/.claude/`, `~/.codex/`, `~/.gemini/`,
    `~/.kimi/`, `~/.cursor/`, `~/.opencode/`, `~/.kilocode/`, `~/.copilot/` (vscode),
    `~/.antigravity/`, `~/.hermes/`.

### Progresso F0 (runtime sadio)

- [x] **aihub-8e4uc** (PR #2103, deployed `74cc6ae62`): resident roda ciclo `all` no 1º
    ciclo e `deferred` depois; teste verde; deploy bem-sucedido; `ai-hub-maintain`
    reiniciado; prova: nenhum `.envrc` vivo contém `1.3.0-fd.6`.
- [x] **aihub-mb73q** (PR #2106 mesclado, bead fechada): prior-state race em
    `_deploy/journal.py::prepare_removal` (parent trocado → already-absent) + teste; CI
    verde. **Deploy `fb0207986` ativo** em 2026-12-02 (14 daemons, maintain pid
    3342163).
- [x] **aihub-2mnoh** (PR #2107 mesclado + deploy `fb0207986`): agents-governance
    relockado; `~/.agents/rules/law.md` contém "Text is Portuguese" — prova no entry
    point real.
- [x] **Deploy rules+skills em português** (manual, sem esperar GitHub): `agents@eb2b239a`
    no venv; cápsula/lei em português em `~/.agents`; `.claude`/`.codex` com skills em
    português; 14/14 daemons ativos. Divergência: `~/.agents/skills` ainda é projeção
    velha (F3).
- [x] **Status Pydantic direto** (`aihub-yyu62`): PR #2108 merged na dev; bloco 308 → 229
    (-26%); união discriminada por `kind` (daemon/telemetry/openmoat/mcp/crg/failure)
    reutilizando `DaemonRuntimeStatus`, `TelemetryStoreHealth`, `OpenmoatDoctorReport` e
    `OpenmoatStatusReport`; `RuntimeStatusComponent.from_report` deriva `ok`/`detail`
    uma vez; `telemetry_health` devolve o modelo; sem `Result[str]`, casts, fallbacks ou
    `filter(None)`; `daemon_status` separado em probe puro + renderer; maintain só
    converte em sucesso a interrupção `exit code(-15)`. Relatório humano via
    `u.Cli.report_render` (`m.Cli.DataReportRequest`). Runtime `ai-hub status` exit 0
    healthy 6/6 e `--json` `healthy=true` na primary (14 daemons), com
    `runtime status healthy` após a tabela via flext-cli c913;
    **todos os seis PRs abertos foram merged na `dev`** (fila #2114) e a cauda #2116
    também merged (`1f6534e4b`): submódulos no save escopado, flext-cli c913 e
    flext-infra af82347df2. A primary adotou a cauda por `--no-ff` (`20b2f1f9d`) e o
    runtime foi reprovado 6/6 com a mensagem após a tabela. Registro da absorção: #2109
    (protocolo tipado + WIP), #2110 (Codex gateway + pipeline v19 já na ponta; teste
    c3b0951c8), #2113 (spec hardening 113/113 no código atual; native projection
    6c6da42aa e tools d34654da8), #2108 (docs c4cd37321), #2100 (mise selectors
    7e05e2e3a) e #2102 (gas-city env, já na ponta); #2112 é stash superado pelo
    `_scoped_roots` (aihub-6xrjj). Reviews dos PRs respondidas e threads resolvidas;
    achados corrigidos em `7207357da` (workspace explícito no bead/body e
    `contribution > 0`).
- [x] **FLEXT report unificado**: `flext-cli` 0.12.0-dev ignorava
    `DataReportRequest.message`; o PR flext-sh/flext-cli#483 foi **merged** (c9136434,
    mensagem após a tabela) e o `uv.lock` do ai-hub foi atualizado para esse commit; a
    prova do status humano com a mensagem segue o sync da venv.
- [~] **Build/test no dono** (`aihub-yyu62`): `uv.lock` alinhado a pyrefly <1.5 e rope
    `1745c16c`; `Protocol _Text` para marcadores str/bytes (pyrefly 1.4.1); link do
    `AGENTS.md` no handoff; orçamento lento 120 s em `config/tooling.yaml`; console do
    primary no fixture de lane; 27 provas de transação real (mise, governança,
    marketplace, workspace, runtime instalado) movidas ao orçamento lento de 120 s;
    22/22 do módulo de retirements e 29/29 de mise. `make build` verde; `make tests`
    final em validação no `dev` já com os PRs #2109/#2102 absorvidos.
- [~] **Atribuição do maintain** (causa raiz): dados
    `algar-6pwc`/`algar-9a40`/`dcos-*` corrigidos; `bd create` ganhou default cirúrgico
    `aihub.project_id` (21 linhas + teste, branch `wip/beads-attribution`), ainda não
    instalado.
- [x] **aihub-uqkmw** (sentinela systemctl): wrappers `~/.local/bin/systemctl` e
    `systemctl-sentinel` **removidos** (shim de PATH); `which systemctl` →
    `/usr/sbin/systemctl`. Causa no código: `gas_city_lifecycle.gascity_dolt_only`
    (`src/ai_hub/services/gas_city_lifecycle.py:733`) para o supervisor;
    `gascity_deploy` a chama em `_gascity_stop_to_dolt`.
- [ ] **aihub-vjtt0 (P0 stable-console)**: runtime ativo roda do checkout
    (`~/.local/bin/ai-hub` → `~/ai-hub/.venv/bin`; 9 units → `~/ai-hub`;
    `runtime/current` ausente). Release bloqueado por
    `AiHubServicesPipelineEvidenceChangedError: CLIProxy
    credential identities
    changed during probes`
    (`_pipeline/cycle.py:171`). Corrigir no dono do pipeline e instalar do release; não
    é aceitável como "pré-existente".

### Beads absorvidas (já abertas)

`ag-c9tk.2/.3`, `ag-5imh.5/.6`, `ag-1jrs`, `ag-pwmy`, `ag-sa5q`, `aihub-gvw99.7`,
`aihub-6sls5.6`, `ag-5imh`, `ag-5imh.3/.4/.7`, `ag-c9tk.4/.5`, `ag-1jrs`, `aihub-8e4uc`
(fechada), `aihub-mb73q` (em andamento).

### Evidências de duplicação suspeita (a validar)

`tool/beads`↔`tool/beads-jira`; `skill-governance`↔`tool/skill-creator`;
`session-extract`↔`session-resume`; `doc-criteria`↔`doc-drift`;
`plan-review`↔`plan-reconciliation`; `architecture/dry`↔`tool/dry-refactoring`;
`runtime-skew-triage`↔`domain/runtime-heal`.

### Limpeza pendente (F4)

`legacy_litter` desligado (`config/governance.yaml:163-178`); `~/.copilot/skills` (53
dirs sem `aihub.managed-by`); `.trash` do Codex (51); `~/.local/state/ai-hub/projects/`
(2116 `envrc` velhos); `wip clean` falha em `.bin/shims` (aihub-h7p26).

### Harvest pendente

`~/.claude/skills/{coordination-protocol,runtime-validation,session-preflight}` sem
dono; ~60 skills sem catálogo (ag-5imh.6); `pge-*`/`evaluator*` são de plugin de
terceiro (fora de escopo).

---

## 1. Por que

Sistema de instruções de agente único, econômico e sem lixo: tudo em português (exceto
FLEXT, público), nada propagado para dentro dos projetos, zero duplicação/conflito,
melhorias dos agentes trazidas de volta ao catálogo, limpeza automática, documentação
completa de cada agente, AI Hub com menos código aderente a CA/DI, SOLID, DRY, SSOT.
Antes disso, runtime sadio.

## 2. Arquitetura alvo (todas as fases constroem)

| Camada             | Dono único                                                                          | Conteúdo                                                                                                                      | Para onde vai                                                                            |
| ------------------ | ----------------------------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------- |
| Fonte              | repo `agents` (`rules/`, `skills/`, `commands/`, `agents/`)                         | uma regra/skill por assunto, em português; FLEXT em inglês; escopo pela tag `route:` (`catalog.py:388-435`)                   | só para homes de agente                                                                  |
| Raiz compartilhada | AI Hub publica **uma vez** em `~/.agents/` (e `~/.claude/` onde for caminho nativo) | skills, commands, regras, MCP, hooks em definição única                                                                       | cada agente lê nativamente ou por link declarado                                         |
| Home por agente    | AI Hub, **só o que o agente não lê da raiz**                                        | config própria do fornecedor                                                                                                  | `config/agents.yaml` reduzido                                                            |
| Projetos           | o próprio projeto                                                                   | só a sua `AGENTS.md`/código; **nunca** skills/cmd/rules propagados                                                            | nada escrito pelo AI Hub (decisão 2026-10-09, `workspace_agent_config_retirement.py:23`) |
| Limpeza            | ciclo `all` do `ai-hub-maintain` + `storage-prune`                                  | remove só resíduo com gestão do AI Hub e autorização de remoção comprovadas; preserva conteúdo manual ou de dono desconhecido | automático, com prova atual e receipt por execução                                       |

Medida de sucesso: arquivos projetados por home caem drasticamente; cada agente aberto
enxerga o mesmo conjunto; `make check` do agents barra duplicata, idioma errado, escopo
ausente.

## 3. Fases (cada uma alimenta a seguinte)

### F0 — Runtime sadio (destrava todo o resto) — EM ANDAMENTO

- [x] **F0.1** aihub-8e4uc: PR #2103 mesclado + deploy `74cc6ae62` + restart maintain +
    prova. **FEITO.**
- [x] **F0.2** aihub-mb73q: PR #2106 mesclado; deploy `fb0207986` registrado em §0. Estado
    atual exige nova prova.
- [~] **F0.3** aihub-uqkmw: sentinela removida (§0); registro da causa de 2026-12-01
    perdido com o journal. Verificar se a causa identificada em §0 foi corrigida;
    runtime atual não verificado.
- [ ] **F0.4** aihub-vjtt0 (P0): destravar release stable-console (acceptance com
    credential identities estáveis), instalar do release e provar console/units/health.

### F1 — Conhecer cada agente (insumo das decisões F2–F4)

- [ ] Pesquisa com fonte oficial + versão instalada medida, por agente: instalação,
    atualização, configuração, consumo de
    skills/commands/regras/hooks/MCP/LSP/modelos/providers; caminhos lidos nativamente
    (`~/.agents/`, `~/.claude/`, `AGENTS.md` global, MCP compartilhado). Sem fonte =
    "não verificado".
- [ ] Dossiê `docs/agents/<agente>.md` no ai-hub, em português, formato único, citando
    linha de `config/agents.yaml` e renderer atual.
- [ ] Matriz (artifact) agente × superfície: hoje (cópia/nativo/ausente) → alvo (raiz
    compartilhada/cópia necessária/impossível) → ganho medido (arquivos, bytes, tokens).
    Define escopo exato de F3/F4.

### F2 — Catálogo único, em português e sem duplicação (repo agents)

Uma passada por pasta faz tudo de uma vez: idioma, deduplicação, harvest e economia.

- [x] Regra dona: `rules/law.md:113` agora diz "Text is Portuguese unless a project
    declares otherwise (FLEXT stays English)"; PR #481 mesclado, bead `ag-5imh.3.1`
    fechada. Publicação na home pendente do deploy `aihub-2mnoh`.
- [x] **F2 rules**: PR #482 mesclado (23 arquivos em português, atribuição obrigatória no
    `bd create`, 31 threads de review resolvidas; waza 127 suítes verde). Publicação
    pendente de novo relock/deploy do ai-hub.
- [x] **F2 skills/agent-wide (SKILL.md)**: PR #483 mesclado (37 SKILL.md, tokenizer com
    acentos, evals alinhados, 19 threads resolvidas). Publicação pendente do mesmo
    relock.
- [x] **F2 skills/agent-wide (references)**: 31 arquivos em português no lane
    `ag-5imh.3.4`; PR #484 mesclado no `agents/dev` (head b3a847e0, 12 threads
    resolvidas, waza 127 suítes verde).
- [ ] Gate em `make check` (`catalog.py`): idioma do arquivo propagado, escopo `route:`
    obrigatório, duplicata de assunto/descrição falha; `find_duplicates.py` já existe em
    `docs/audit/` e testado. **Entra por último**, quando rules/skills/commands
    estiverem traduzidos; antes disso o gate ficaria vermelho sem permitir fatia verde.
- [ ] Passada por pasta (um PR cada, conforme o
    [ciclo de entrega](https://github.com/datacosmos-br/agents/blob/dev/rules/workflow/agent-delivery-doctrine.md#o-ciclo-de-entrega)):
    `rules/` → `skills/agent-wide` → `skills/project-wide` → `skills/tool` →
    `skills/domain` → `commands/` → `agents/`. Em cada arquivo: traduzir; unir ou
    delimitar par duplicado (filha referencia mãe); adotar ou apagar candidato de
    harvest daquela área; encolher frontmatter e mover detalhe para `references/`.
- [ ] Fecha `ag-c9tk.2/.3`, `ag-5imh.5/.6`, `ag-1jrs`.

### F3 — AI Hub publica por raízes compartilhadas (menos código)

- [ ] Por superfície da matriz: um escritor único para `~/.agents/` (skills, commands,
    regras, MCP, hooks em definição única); por home, só a adaptação que o agente exige
    (link declarado ou caminho nativo; sem shim).
- [ ] Apagar renderers, placements e cópias que a matriz tornou desnecessários; config em
    `config/`, portas injetadas, sem lógica repetida entre renderers (CA/DI, SOLID, DRY,
    SSOT). O código diminui.
- [ ] Fecha `aihub-gvw99.7`, `aihub-6sls5.6`, `ag-pwmy`, `ag-sa5q`.

### F4 — Limpeza automática (o lixo não volta)

- [ ] Ciclo `all` do maintain: ligar `legacy_litter` com retenção declarada; podar
    resíduos de checkouts inexistentes em `~/.local/state/ai-hub/projects/*` e homes
    gerenciadas somente com gestão do AI Hub e autorização de remoção comprovadas para
    cada alvo. Ausência de `aihub.managed-by` não prova gestão nem abandono: preservar
    conteúdo manual ou de dono desconhecido. A primeira execução lista o escopo para
    aprovação; a automação mantém prova atual de gestão, autorização, retenção e receipt
    em cada execução.
- [ ] `storage-prune`: `.trash` do Codex com a mesma retenção do Trash (30 d).
- [ ] `wip clean` aceita arquivos ignorados gerados por `make setup` (falhou em
    aihub-h7p26 por `.bin/shims`).

### F5 — Fechamento

- [ ] Deploy de todas as homes; segunda rodada sem mudança; validador de skills 0 falhas;
    cada agente aberto mostra o mesmo conjunto.
- [ ] Docs/ADRs atualizados; todas as beads deste plano fechadas com evidência;
    `wip clean` de todas as lanes.

## 4. Regras de execução

`ai-hub wip` para o ciclo; gates, testes incrementais e tratamento de teste lento seguem
os
[comandos canônicos](https://github.com/datacosmos-br/agents/blob/dev/rules/workflow/canonical-commands.md)
e o
[ciclo de entrega](https://github.com/datacosmos-br/agents/blob/dev/rules/workflow/agent-delivery-doctrine.md#o-ciclo-de-entrega)
vigentes. Trate os comentários de PR; nunca destrua trabalho alheio (`~/ai-hub` tinha
trabalho de outro ator no registro); apagar fora do próprio trabalho exige aprovação.

## 5. Verificação

| Fase | Prova                                                                                                                                            |
| ---- | ------------------------------------------------------------------------------------------------------------------------------------------------ |
| F0   | envrc corretos; supervisor sem paradas; PRs mesclados; deploy verde                                                                              |
| F1   | 10 dossiês com fonte; matriz publicada                                                                                                           |
| F2   | gate novo verde; 0 duplicata; 0 arquivo propagado não-FLEXT em inglês                                                                            |
| F3   | contagem de arquivos projetados antes/depois; diff do ai-hub com menos linhas; agentes enxergam o mesmo conjunto                                 |
| F4   | cada remoção tem prova atual de gestão do AI Hub, autorização e retenção, com receipt; conteúdo manual ou de dono desconhecido permanece intacto |
| F5   | deploy idempotente; beads fechadas                                                                                                               |

## 6. Próximo passo imediato (executar agora)

1. Reconciliar `ag-5imh.3.4` com o PR #484 já mesclado (§F2), verificando o recibo e o
    estado da bead; não repetir a implementação entregue.
2. Relock do ai-hub para a ponta que contém rules+skills em português; deploy e prova:
    `~/.agents/rules/law.md`/`rules/*` e skills em português nos homes.
3. F2 restante: `skills/project-wide` (28), `skills/tool` (27), `skills/domain` (12),
    `skills/framework` (11), `skills/technology` (12), `commands/` (23), `agents/` (71
    perfis); depois o gate de idioma/duplicata.
4. F0.4: destravar acceptance do stable-console (`_pipeline/cycle.py:171`), instalar do
    release e provar.
5. F0.3: verificar no dono se a causa apontada em §0 foi corrigida e provar o runtime
    atual; não reinstalar a sentinela já removida.

## 7. Riscos conhecidos

- **GitHub Actions major outage (2026-12-02)**: runs de `pull_request` não
    iniciam/concluem e o check exigido não entra no rollup; `workflow_dispatch` roda mas
    não substitui o check do PR. Merge fica bloqueado até o serviço voltar; retomar com
    close/reopen ou novo push e aguardar run de `pull_request` verde. Evidência:
    githubstatus.com `Actions: major_outage` às 16:50Z.
- Host budget gate (ai-hub) pode bloquear make check; corrija a causa pelo dono
    conforme os
    [comandos canônicos](https://github.com/datacosmos-br/agents/blob/dev/rules/workflow/canonical-commands.md).
    Tempo ou CPU isolados não provam abandono nem autorizam encerrar processo alheio.
- Deploy pode falhar por "publication target appeared after planning" se um arquivo
    aparecer durante o ciclo; preserve seu conteúdo, verifique gestão e autorização
    atuais e reconcilie pelo dono da publicação antes de tentar de novo.
- A regeneração de `~/.claude/CLAUDE.md` depende de prova atual de gestão e
    autorização; a classificação histórica como projeção não autoriza remover conteúdo
    manual ou desconhecido.
