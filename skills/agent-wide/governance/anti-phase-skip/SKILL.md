---
name: anti-phase-skip
description: "Impede fechar uma fase sem o ciclo completo: runtime, gates, merge e prova pós-merge. USE FOR: declarar fase, slice ou tarefa como DONE ou avançar para a próxima."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:router"]'
  version: 1.2.0
---

# Anti-pulo de fase

Pular um ciclo de fase é defeito crítico de entrega. Cria alegações falsas de DONE,
comportamento não mesclado, validação estagnada, estado de tracker aberto, WIP abandonado
e falhas de runtime que testes unitários verdes não expõem.

Ative antes de mudar tarefas, avançar uma fase do plano, fazer handoff ou alegar
conclusão. Leia o [procedimento completo](references/procedure.md).

## Cursor do plano

Mantenha o objetivo e o cursor do plano em até 4k tokens: fase atual, próximo passo e
ponteiros de evidência (bead, SHA, `path:linha`). O detalhe vive na bead (`$wip-beads`)
e cada fatia vai a um subagente (`$dispatch-agent`); o pai mantém objetivo, review,
merge e fechamento.

Uma fase só é DONE quando o item 10 de `rules/law.md` vale com evidência fresca: runtime
real, gates nativos, PR revisado mesclado na branch de integração, runtime pós-merge, zero
resíduo e fechamento do tracker. Toda fronteira de fase e o fim do plano aplicam isto; uma
fase sem seu PR integrado fica aberta
(`operator-order-2026-11-21-integration-pr-every-phase`). Um passo faltando mantém a fase
aberta, nada começa ao lado dela, e trabalho incompleto é empurrado só para uma ref de
preservação.

Uma validação de token externo excluída antes da invocação é registrada como
`NOT EXECUTED`, não verde, e não vira passo faltante da fase. Se invocada, é aplicável e
qualquer falha de credencial ou runtime continua vermelha.

Só decisão explícita do operador pode pausar, reordenar ou substituir uma fase. Check
falho, review acionável, PR aberto, aprovação pendente ou conflito de merge é trabalho
dentro da fase: corrija, publique, revalide e continue até o pouso. Reporte e peça ajuda
só depois de esgotar toda correção autorizada e a condição restante for externa ou exigir
nova autoridade. Durante suspensão de tracker, não crie tracker ou ledger substituto,
preserve evidência só em Git/PR/CI separadamente autorizados, e mantenha o fechamento
indisponível.
