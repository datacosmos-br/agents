---
name: incident-postmortem
description: "Conduz um incidente de produção até a restauração e redige o postmortem sem culpa, com causa e gatilho separados e ações verificáveis. USE FOR: serviço degradado ou fora do ar, ou escrever o postmortem de um incidente já resolvido. DO NOT USE FOR: auditar a sessão de um agente (session-postmortem)."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0032] Incidente e postmortem sem culpa

Restaure primeiro, explique depois, e registre o que o sistema permitiu, nunca quem
errou. O método está em [procedimento](references/procedure.md).

## Contrato

1. Declare o impacto medido (quem, quanto, desde quando) antes de qualquer hipótese.
2. Incidente ativo: restaure o serviço por correção à frente (`$fix-forward`),
   registrando cada passo e a hora no registro do incidente (a bead só onde Beads está
   selecionado, `rules/workflow/beads-traceability.md`; senão o PR ou o handoff).
   Incidente já resolvido: confirme o estado restaurado, sem nova intervenção, antes de
   analisar.
3. Só depois de confirmada a restauração prove a causa pelo `$systematic-debugging`.
4. O postmortem separa causa raiz (condição latente) de gatilho (evento que a expôs);
   erro humano nunca é causa raiz.
5. Cada ação tem tipo, dono, bead (onde Beads está selecionado) e um estado final
   verificável; ao menos uma previne ou mitiga.
6. Sem dado, escreva `[TBD]`; nunca invente número, dono ou bead.

Sem notas, linha do tempo ou impacto, o postmortem bloqueia: nomeie o que falta e peça.
