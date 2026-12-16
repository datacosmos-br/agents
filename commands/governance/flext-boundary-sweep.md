---
name: flext-boundary-sweep
description: >-
  Audit and exterminate CLI/API boundary violations across one authorized FLEXT
  population: each finding keeps its cause, owner and consumer rewiring, and a bead
  closes only with the gate and the real entry point green.
argument-hint: "<repo-filter or workspace path>"
metadata:
  aihub.tags: '["decision:ADR-0048","effective:2026-12-16","route:project"]'
---

# Varredura da fronteira FLEXT CLI/API

Resolva a população autorizada de `$ARGUMENTS`, do tracker e do plano vigente; sem
população nomeada, recuse começar. O outcome é `rules/architecture/cli-api-boundary.md`;
o procedimento de CLI é de `$flext-cli`, o de serviço é de `$flext-service`, e a
composição é de `$dep-injection` e `$clean-architecture`. Esta skill-comando possui
apenas a varredura e o ciclo de extermínio.

Em ambiente de agente, comandos crus são bloqueados: descubra, meça, grave e feche
por `ai-hub <comando> <subcomando>` (`ai-hub wip` para a lane, `ai-hub run --` para
comando governado). Verbo faltando é defeito do dono: registre e repare o dono FLEXT
na mesma fase, nunca contorne por shell.

## G0 — Fixar a régua

Registre repositório e SHA da fonte de governança, versão do ast-grep, catálogo de
regras (`gates/ast_grep/cli_api_boundary`), fixtures positivas/negativas e os
repositórios/SHAs alvo. Compare contagens só sob a mesma régua.

## G1 — Descobrir sem mutação

1. Rode o catálogo sobre a população inteira e confirme cada achado na fonte.
2. Agrupe por causa (regra, dono, consumidores afetados), nunca por arquivo.
3. Classes que sempre falham: handler resolve colaborador por nome, registro,
   container ou global; handler lê argv, imprime sucesso ou chama `sys.exit`;
   `typer`/`click` importado fora do adapter privado; handler instancia adapter
   concreto em vez de porta; camada interna importa CLI/API; componente é
   customizado fora de adapter genérico e reutilizável; valor de operador embutido
   em vez de configuração genérica; subcomando expõe passo interno em vez do caso de
   uso atômico (um `close` fecha bead, PR e workspace juntos; `close-bead` não existe).
4. Registre comando, cwd, exit e saída decisiva de cada medição.

## G2 — Resolver a decisão de interface

Compare manter, migrar junto e migrar misto com tabela de consumidores, impacto e
custo. Aplique a decisão já autorizada; decisão material sem autorização bloqueia só
a mutação dependente.

## G3 — Corrigir o dono e exterminar

Corrija a regra, a skill, o comando, o uso, o teste ou o adapter no seu dono. Reescreva
todos os consumidores e remova a construção antiga no mesmo candidato: sem alias,
fallback, placeholder ou período de compatibilidade. Orientações de uso, beads,
ADRs, testes, documentação, rules, skills e rewiring mudam juntos e pousam juntos
no ciclo FLEXT SOP DONE. Um código fora do padrão é exterminado, não anotado.

## G4 — Integrar por dependência

Ordene pelo grafo de dependências. Para cada unidade composta, use
`$conformance-sweep-loop`, `$make-check` e `$verification-loop`: pin reconciliado
pelo dono do ambiente, reescrita pelo verbo nativo, ponto fixo provado. Siga
`rules/git/gitflow-branch-pr.md` e `rules/workflow/agent-delivery-doctrine.md` para
review, hook, CI e integração.

## G5 — Provar o runtime

Prove cada alvo pelo entry point público do runtime entregue no SHA de integração:
help, entrada inválida, sucesso e falha; o gate falha em fixture negativa e passa na
positiva; o bead fecha com o commit integrado. Uma amostra não prova a população.

Relate população coberta, achados antes/depois por unidade, dono e consumidores
alterados, resíduo removido, evidência por comando e disposição de integração. O
tracker ativo é a única fila; este comando não cria fila paralela.
