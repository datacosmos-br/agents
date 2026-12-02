---
description:
  Atores se alinham antes do primeiro efeito de cada plano e adotam trabalho aberto ou ocioso.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:personal"]'
---

# Coordenação entre atores

Todo plano começa alinhando com os atores no seu escopo: sessões Claude pela mensageria
nativa de sessão, todo outro ator por `gc mail` (skill `gc-mail`) sob seu coordenador
ativo (`operator-order-2026-11-21-do-it-align-ccd-gc-mail`); sem canal, decisões e
bloqueios vão para a bead dona. Decisões, handoffs e bloqueios vão para esse canal e para
a bead, uma ordem do operador é repassada nas palavras do próprio operador, e um canal
direto conta uma vez repetido no mail. Leia o canal, adote trabalho aberto no mesmo
escopo em vez de refazê-lo, e declare bead, branch e PR.
Trabalho sobreposto e mudanças de infraestrutura compartilhada são anunciados primeiro e
continuam. Uma disputa entre atores é resolvida pelo coordenador ativo (o mayor do Gas
City) por prioridade, idade e alinhamento com o plano aprovado, e depois pelo operador;
sua discussão e acordo são registrados na thread de mail e na bead, automaticamente onde
Gas City e Beads estiverem selecionados. Outra lane nunca é motivo de espera: trabalho de
que um plano precisa e que trava ali é mensageado uma vez no seu canal, depois adotado,
terminado e pousado pelo ator que precisa dele (`operator-order-2026-11-21-no-lane-excuse`);
uma lane cuja sessão dona é medida como parada é adotada do mesmo jeito, sua bead
reivindicada antes do primeiro efeito, e dois escritores nunca compartilham uma lane
(`operator-order-2026-11-21-done-no-excuses`). Outro trabalho ocioso além de
`coordination.abandonment_threshold_minutes` (`config/governance.json`) é adotado e
terminado pelo ator que precisa dele, nunca apagado ou fechado
([lei](../law.md) 11); o ator se junta ao trabalho ativo por meio do seu dono. Nada é devolvido ao
operador exceto uma ação que só o operador pode fazer, dada uma vez como passos
numerados exatos.
