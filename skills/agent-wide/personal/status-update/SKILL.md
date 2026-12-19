---
name: status-update
description: "Produz atualização de status em Feito, Próximos passos e Impedimentos, citando beads, PRs e a data de corte, sem inferir conclusão sem evidência. USE FOR: reportar andamento de projeto, lane, plano ou ciclo a partir de beads, PRs, handoffs e notas."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0049] Atualização de status

Resuma o andamento com evidência e data de corte. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Confirme projeto, período e público; declare a data de corte e as fontes
   indisponíveis.
2. Estruture em Feito, Próximos passos e Impedimentos, em bullets curtos.
3. Cada item cita bead, PR ou documento; concluído exige evidência, e ausência de
   atualização não prova conclusão.
4. Distinga concluído, em andamento, próximo passo proposto e impedimento; não atribua
   responsável nem data sem evidência.
5. Várias fontes se conciliam antes; sem mudança desde o corte anterior, não repita
   histórico como novo; fontes divergentes vão para `inconsistency-detection`.
6. Gerar o status não autoriza alterar beads nem comunicar terceiros; a verdade dos
   fatos segue `rules/law.md` (lei 1).

Projeto, período ou fontes ausentes bloqueiam: nomeie o defeito e peça o recorte.
