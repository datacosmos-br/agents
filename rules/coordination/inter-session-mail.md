---
description:
  Atores se alinham antes do primeiro efeito de cada plano e adotam trabalho aberto ou ocioso.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:personal"]'
---

# [R0006] Coordenação entre atores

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
numerados exatos. Concessão exclusiva: peça ao operador uma vez com evidência e prossiga
no desbloqueado.

## Sweep de lanes e colisão (operador, 2026-12-07)

Quando o operador ordena preservar e aposentar lanes/worktrees de toda a frota:

- Um dono de sweep por vez, declarado no thread `[coord]`; ninguém roda `wip sweep` ou
  `wip clean` até `[coord] landed`.
- Antes de escrever, cada sessão declara bead, branch, PR, worktree e fence de arquivos;
  fences sobrepostos aguardam arbitragem do city hall.
- Gates pesados (`make check`, `make tests`, `make upg`, `wip sweep`) rodam em janela
  declarada `gate-window START/END`, nunca dois simultâneos.
- Preservação e aposentadoria seguem a [varredura de lanes](../workflow/fleet-lane-sweep.md),
  incluindo o WIP completo, o manifesto, as exceções ativas e a declaração do operador;
  a [regra de branch e PR](../git/gitflow-branch-pr.md) rege a prova de integração.
- Worktree com índice unmerged/conflito não vira ref git: preservar bundle/arquivo por
  path absoluto e reportar para adjudicação; nunca destruir.
- Subject `[coord]`; ACK/contraproposta no thread; sem ACK não autoriza adoção, mas a
  ordem do operador cobre o sweep.
