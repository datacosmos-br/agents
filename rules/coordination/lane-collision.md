---
description: Uma sessão trabalha em uma única lane; nunca edita a worktree, o branch ou o WIP de outra sessão
capsule_summary: |
  Uma sessão = uma lane = um bead + uma worktree própria. Identidade
  `wip/<bead-id>` e worktree `~/<project>-wip-<bead-id>`; o bead é reivindicado
  antes de editar. O checkout primário e `dev` são só integração: mudanças entram
  por PR/merge, nunca por edição direta. Não editar, resetar, stashar ou forçar
  push na lane de outra sessão; adotar por cherry-pick. Worktree/branch só é
  removida pelo dono e após constar preservada no manifesto. Gate de admissão e
  locks compartilhados não são burlados.
metadata:
  aihub.tags: '["decision:operator-2026-12-07","effective:2026-12-07","route:both"]'
---

# Colisão entre sessões

O operador exige que as sessões trabalhem sem colidir. A unidade de trabalho é a
**lane**: um bead, um branch, uma worktree, uma sessão.

1. **Uma sessão, uma lane.** A sessão edita apenas a própria worktree. O checkout
   primário e o branch `dev` são de integração: mudanças entram por pull request e
   merge, nunca por edição direta no workspace compartilhado.
2. **Identidade**. Branch `wip/<bead-id>`; worktree `~/<project>-wip-<bead-id>`.
   A lane só começa depois de reivindicar o bead (`bd claim`) e consultar o
   manifesto de lanes preservadas.
3. **Nunca tocar lane alheia.** Não editar, `reset --hard`, `stash`, `checkout`
   ou force-push em branch/worktree de outra sessão. Trabalho alheio é adotado por
   cherry-pick, com a proveniência preservada.
4. **WIP alheio é dado, não lixo.** Antes de remover qualquer worktree ou branch,
   o WIP precisa constar commitado e empurrado no manifesto
   (`preserve/<data>/<worktree>`); sem isso, a lane permanece.
5. **Mudança compartilhada é PR.** Arquivos globais (`AGENTS.md`, governança,
   `dev`, locks) mudam por PR com review; nenhuma sessão os reescreve direto.
6. **Locks são compartilhados.** O gate de admissão e os locks de infra
   (`flext-infra.lock`, `.beads`) não são burlados; espera-se a vez ou pede-se ao
   operador.
7. **Fim de lane.** Ao terminar, a branch é empurrada, o manifesto atualizado e a
   worktree só é retirada depois de `PRESERVED`/`CLEAN`. Lane ativa = bead
   `in_progress`.
8. **Conflito de autoridade** vira pergunta precisa ao operador; o resto prossegue.
