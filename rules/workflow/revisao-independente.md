---
description: Toda mudança é validada por quem fez e por um revisor independente lançado como subagente; nada com aviso, erro ou incompleto é gravado
capsule_summary: |
  Toda mudança de código ou governança é validada por dois agentes: quem fez e um
  revisor independente lançado como subagente, que recebe só o pedido (bead ou spec), o diff,
  a documentação, as ADRs, as regras de review do projeto e os comentários do PR,
  inclusive resolvidos, sem briefing inicial sobre o plano ou o raciocínio do autor.
  Revisa com rigor máximo e, ao aprovar o head do PR aberto pelo `wip save`,
  grava ele mesmo o veredito com `ai-hub wip approve --bead <id>` (`gc.review.verdict=APPROVED` no SHA do head
  do PR, exigido pelo ship e pelo land, ADR-0045 do ai-hub); o autor nunca grava
  a própria aprovação.
  Quem faz alinha antes docs e ADRs; o revisor confere
  a entrega contra o pedido, a documentação e as ADRs, aponta toda divergência entre as
  três e lê todo comentário do PR, inclusive os marcados como resolvidos. Nada é
  commitado, salvo, aberto como PR ou mesclado com aviso, erro ou implementação
  incompleta da lane; só a ref de preservação autorizada guarda trabalho inacabado.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-17","route:both"]'
---

# Revisão independente por dois agentes

Delta da [lei](../law.md) 10, por ordem do operador
(`operator-order-2026-12-04-two-agent-review`): toda mudança de código ou governança é
validada por quem a fez e por um revisor independente lançado como subagente, que recebe
só o pedido (bead ou spec), o diff, a documentação, as ADRs, as regras de review do
projeto e todos os comentários do PR, inclusive resolvidos, sem briefing inicial sobre o
plano ou o raciocínio do autor, e revisa com rigor máximo. Quem faz alinha antes as ADRs
e docs donas ([lei](../law.md) 12); o revisor confere a entrega contra o pedido e contra
essa documentação e essas ADRs, e aponta toda divergência entre as três. Revisar um PR
inclui ler todos os comentários de revisão, inclusive os já marcados como resolvidos, e
conferir no texto final se cada correção está certa; achado se corrige na causa e passa
por nova revisão. O ship e o land do ai-hub exigem `gc.review.verdict=APPROVED`
preso ao SHA do head do PR (ADR-0045 do ai-hub); quem grava esse veredito é o
próprio revisor, que depois do `wip save` abrir o PR roda
`ai-hub wip approve --bead <id>` sobre o head revisado (sem tracker disponível, o
veredito e o SHA revisado vão registrados no PR, pela
[rastreabilidade](beads-traceability.md)), e o autor nunca grava a própria aprovação
(`operator-order-2026-12-17-reviewer-records-verdict`).
Nada é commitado, salvo, aberto como PR ou mesclado com aviso, erro ou
implementação incompleta da lane; só a ref de preservação autorizada de
[gitflow-branch-pr](../git/gitflow-branch-pr.md) guarda trabalho inacabado. Rollback e o
resto seguem a [lei](../law.md) 6, 10 e 11.
