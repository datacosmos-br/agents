# Handoff: Fronteira FLEXT CLI/API enforçada (ag-qvk2)

<!-- TOC START -->

- [Goal](#goal)
- [Regras da retomada](#regras-da-retomada)
- [Tabela de estado](#tabela-de-estado)
- [Próximo passo](#proximo-passo)
- [Defeitos conhecidos e donos](#defeitos-conhecidos-e-donos)
- [Decisões pendentes do operador](#decisoes-pendentes-do-operador)
- [Lições operacionais](#licoes-operacionais)

<!-- TOC END -->

## Goal

Tornar obrigatório, para todo agente, o padrão FLEXT: CLI declarativa com subcomandos
roteados a handlers de serviço, e composição CA/DI pelo flext-core, com 100% de
desacoplamento entre usuários de CLI/API e a implementação. Entregar, no repo agents
(agents-governance, fonte canônica):

1. Regra sempre-ativa em rules/architecture/ + ADR aprovado.
2. Skills donas ajustadas: flext-cli, flext-service, flext-development (router),
    dep-injection, clean-architecture; correlatas (solid, flext-result, flext-config,
    settings-vs-config, pydantic-development) quando tocadas.
3. Comando de varredura em commands/governance/ com ast-grep, agrupando por causa e
    registrando evidência.
4. Gate ast-grep para consumidores FLEXT pelo catálogo nativo do flext-infra
    (EnforcementCatalog): falha em handler que resolve dependência por
    nome/registro/container/global, lê argv, imprime sucesso, chama sys.exit, importa
    typer/click fora do adapter, instancia adapter concreto em vez de porta, ou faz
    camada interna importar CLI/API; expõe verbo de passo interno em vez do caso de uso
    atômico (ex.: `close-bead` em vez de `close`, que fecha bead, PR e workspace
    juntos); passa em código conforme.
5. Propagação em ciclo SOP DONE: uso, documentação e skills mudam e pousam juntos;
    build do agents-governance, projeção ~/.agents, AGENTS.md/cápsula,
    config/governance.json e skills.json, evals.
6. ~/gc como fornecedor das skills gc-* do Gas City; agents-governance só
    projeta/consome, sem duplicata.

## Regras da retomada

- Repo ~/agents; lane ~/agents-wip-ag-qvk2, branch wip/ag-qvk2; bead ag-qvk2. Nunca
    tocar o checkout primário nem lanes alheias.
- Em ambiente de agente, comandos crus (`git`, `bd`, `gh`, `sed`, `awk`, `find`,
    `grep`, ...) são bloqueados: toda ação passa por `ai-hub <comando> <subcomando>`;
    verbo faltando é reparado no dono FLEXT na mesma fase.
- `gh`/GitHub de PR (comentários e checks) é operado por `ai-hub wip`; o forge de
    governança mantém auto-merge squash, delete branch e proteção das branches internas
    por rulesets.
- Antes de cada fase: docs, memória (OpenViking), ADR e beads atualizados; depois,
    atualização contínua a cada etapa.
- Fim de fase: commit na ponta da lane, merge --no-ff de origin/dev, runtime funcional
    provado (make lints + testes estreitos; make check no commit) antes da fase
    seguinte.
- Migração atômica e sem volta: sem alias, fallback, placeholder ou compatibilidade;
    extermínio do artefato antigo na mesma fase.
- Só o operador escreve regra: texto exato de cada regra/ADR levado ao operador; sem
    sim explícito, sem commit/PR.
- PR → revisão independente → merge gitflow; nunca reescrever história; preservar
    trabalho alheio; declarar comando, cwd, exit e saída decisiva.

## Tabela de estado

| Fase                    | Bead    | Estado          | Evidência                                                                                                                                                                                                                                             |
| ----------------------- | ------- | --------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| F0 registro             | ag-qvk2 | FEITO           | bead criado e in_progress; lane wip/ag-qvk2 @ a2d721d9; memória registrada; este goal                                                                                                                                                                 |
| F1 regra+ADR+skills     | ag-qvk2 | FEITO (slice)   | regra aprovada e gravada; ADR-0048 Accepted; 5 skills ajustadas; comando flext-boundary-sweep criado; make lints verde                                                                                                                                |
| F2 comando de varredura | ag-qvk2 | FEITO (slice)   | commands/governance/flext-boundary-sweep.md no PR #635; eval de comportamento da fronteira na suíte da skill flext-cli (evals/flext-cli/tasks/boundary-atomic-command.yaml); uso em população real no F6                                              |
| F3 gate do consumidor   | ag-qvk2 | FEITO (slice)   | catálogo ast-grep empacotado na flext-cli; gate em src/agents_governance/cli_api_boundary.py; fixtures positivas/negativas; uma invocação ast-grep por população (09294cf8); suíte estreita verde: 3 passed em 1.60s (tests/test_cli_api_boundary.py) |
| F4 gc-* via ~/gc        | ag-qvk2 | FEITO (provado) | 8/8 skills removidas resolvem em ~/gc: core.gc-{agents,city,dispatch,mail,rigs,work} e gascity.mayor pelo pack; gascity-docs em ~/gc/.claude/skills; governança sem duplicata                                                                         |
| F5 propagação+merge     | ag-qvk2 | EM EXECUÇÃO     | PR #635 pousado (2952e4c8); lane alinhada (a667ea34..e334c529); ponta dev pina agents-governance 3c43c1db (contém a regra); publicando ~/.agents por worktree limpa de dev (`make setup` em background)                                               |
| F6 ai-hub consumidor    | a criar | PENDENTE        | máximo CA/DI, config genérica, adapters reutilizáveis, extermínio de customizações; `wip close` atômico (bead+PR+workspace), sem `close-bead`                                                                                                         |

## Próximo passo

F2/F3: catálogo ast-grep + runner + fixtures positivas/negativas do gate; depois
aprovação do texto do ADR-0048 e propagação.

## Defeitos conhecidos e donos

- ai-hub CLI indisponível: o checkout primário `~/ai-hub` está na lane
    `wip/aihub-83a48` com merge não resolvido (`UU`) em
    `src/ai_hub/services/wip_lifecycle.py` (marcadores nas linhas 4256-4276). Dono:
    sessão da lane `wip/aihub-83a48`; não editei.
- Gate de admissão compartilhado: a suíte estreita expirou 900 s esperando o gate de
    testes retido por outra worktree (`check-converge`); `make check` passou de 11 min
    sem sinal. Dono do custo: admissão de gate do flext-infra (ai-hub). Não burlar o
    lock; reparar no dono.
- Revisão independente por subagente bloqueada: modelo `qwen3.8-max` sem acesso neste
    workspace. Dono: acesso de modelo do operador/admin.

## Decisões pendentes do operador

- Nenhuma (ADR-0048 aceito em 2026-12-16).

## Lições operacionais

- ~/.agents é projeção instalada; a fonte canônica é ~/agents.
- O checkout primário ~/agents está numa branch de preservação suja: não tocar.
- ~/gc já tem symlinks de skills do pack do Gas City; a autoridade deve ficar lá, sem
    duplicata na governança.
