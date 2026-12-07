---
name: fleet-conformance-sweep
description:
  Run the FLEXT trio/fleet conformance sweep using the frozen-ruler phases; records
  ruler, discovers, gates decisions, lands per-repo with runtime proofs.
argument-hint: "[optional repo-filter, e.g. charts|gitops|root]"
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-09-11","route:project"]'
---

# Varredura de conformidade da frota FLEXT

Resolva a população autorizada de `$ARGUMENTS` e do plano vigente. Reutilize esse
plano e seu tracker. `$flext-development` identifica a lei da revisão selecionada;
`$conformance-sweep-loop` conduz cada unidade de causa e seus consumidores.

## G0 — Fixar a régua

Registre repositório e SHA do validador, configuração do scan, limiares, modos e
repositórios/SHAs alvo. Compare contagens apenas sob essa mesma régua. Se a revisão
do dono mudar, atualize a régua e recalcule a evidência dependente.

## G1 — Descobrir sem mutação

1. Quando CRG estiver selecionado, componha `$crg` para provar o frescor e obter
   consumidores, impacto, resíduos e candidatos de refatoração. Sua instalação e
   coleta pertencem ao AI Hub.
2. Use os diagnósticos públicos do Infra para o censo de facades, consumidores e
   composição de namespaces. Resolva modelos, opções e operações somente de leitura
   na revisão consumida; `$flext-gates-as-products` identifica o dono vigente.
3. Componha `$codemod` para selecionar o catálogo empacotado e o overlay do projeto.
   Meça o escopo completo pelo diagnóstico declarado, sem executar reescrita nesta
   fase. Regras novas seguem autoria e fixtures da skill, em cópias de teste.
4. Produza D1 (consumidores de charts), D2 (facades de gitops), D3 (contratos de helpers)
   e D4 (protocolos candidatos a resíduo), quando esses alvos pertencerem ao escopo.
   Confirme achados estáticos na fonte, configuração, consumidores e testes.

## G2 — Resolver decisões de interface

Compare correção interna, migração conjunta e migração mista, com tabelas de
consumidores, impacto e custo. Aplique a decisão já autorizada; uma decisão material
sem autorização mantém fechada apenas a mutação que dela depende.

## G3 — Corrigir o dono

Corrija ambiguidade ou restrição indevida no validador antes de migrar consumidores.
Não renomeie consumidores em massa para satisfazer uma regra incorreta. Entregue a
revisão pelo próprio projeto; `$search-first` e `$ssot` resolvem capacidade e autoridade.

## G4 — Integrar por dependência

Derive a ordem dos projetos do grafo de dependências vigente. Para cada unidade,
componha `$conformance-sweep-loop`, `$make-check` e `$verification-loop`: reconcilie
pins pelo dono do ambiente, faça a reescrita autorizada pelo verbo nativo e prove o
ponto fixo. Siga `rules/git/gitflow-branch-pr.md` e
`rules/workflow/agent-delivery-doctrine.md` para review, hook, CI e integração.

## G5 — Provar o runtime

`flext-core → flext-cli → flext-tests → flext-infra → charts → gitops → root`. Per repo:
hermetic deps (`env -u VIRTUAL_ENV -u UV_PROJECT_ENVIRONMENT`), pinned lock + cooldown,
structural rewrites through `make mod` to a verified fixed point (never direct ast-grep
or an engine module), then the
[delivery cycle](../../rules/workflow/agent-delivery-doctrine.md#o-ciclo-de-entrega)
(runtime proof and the narrow tests of the change; the commit hook runs `make check`
and CI runs `make check` and the suite, per `rules/workflow/make-check-uma-vez.md`), scoped
commit → **PR** (no develop bypass), merge, gates on merged SHA.

A aceitação dos testes, duplicação e importação de `flext_cli` no ambiente recém
provisionado vem dos gates atuais do projeto. Registre comando, diretório, exit,
saída decisiva e revisão por etapa; retenha as quatro fontes de evidência exigidas
pelo plano vigente. Uma amostra não prova a população inteira.
