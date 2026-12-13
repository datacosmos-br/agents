---
description: Uma sessão trabalha em uma única lane; nunca edita a worktree, o branch ou o WIP de outra sessão
capsule_summary: |
  Uma sessão = uma lane = um bead + uma worktree própria. Identidade
  `wip/<bead-id>` e worktree `~/<project>-wip-<bead-id>`; o bead é reivindicado
  antes de editar. O checkout primário e `dev` são só integração: mudanças entram
  por PR/merge, nunca por edição direta. Não editar, resetar, stashar ou forçar
  push na lane de outra sessão; adotar com `git merge --no-ff`. Worktree/branch só é
  removida pelo dono e após constar preservada no manifesto. Gate de admissão e
  locks compartilhados não são burlados. Toda execução de agente, sessão ou subagente
  roda com teto de 2 vCPU e 8 GB (`systemd-run --user --scope -p CPUQuota=200% -p
  MemoryMax=8G -- <comando>`) e paralelismo nunca acima de 4; mais só pedindo ao operador com o
  motivo (`operator-order-2026-12-05-load-cap`).
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:both"]'
---

# Colisão entre sessões

O operador exige que as sessões trabalhem sem colidir. A unidade de trabalho é a
**lane**: um bead, um branch, uma worktree, uma sessão.

1. **Uma sessão, uma lane.** A sessão edita apenas a própria worktree. O checkout
   primário e o branch `dev` são de integração: mudanças entram por pull request e
   merge, nunca por edição direta no workspace compartilhado.
2. **Identidade**. Branch `wip/<bead-id>`; worktree `~/<project>-wip-<bead-id>`.
   A lane só começa com a operação **atômica e escopada por sessão** do tracker,
   nomeando o bead (o claim do bead, com a identidade da sessão), e depois de
   consultar o manifesto de lanes preservadas. Um claim genérico, sem bead ou sem
   sessão, não prova posse.
3. **Nunca tocar lane alheia.** Não editar, `reset --hard`, `stash`, `checkout`
   ou force-push em branch/worktree de outra sessão. Adoção exige **prova medida de
   que a sessão dona parou** (claim/lease inativo, sem processo vivo), transferência
   de posse no tracker, captura do WIP não commitado da dona (commitado e
   preservado no forge, ou comprovadamente limpo) e integração pela
   [doutrina de entrega](../workflow/agent-delivery-doctrine.md); nunca se
   adota um snapshot parcial de dono vivo nem se deixa WIP não commitado para trás.
   Antes da integração, todo WIP da dona está capturado em commit: o merge transfere apenas commits,
   então toda alteração não commitada é preservada primeiro em ref autorizado no forge
   (`preserve/<data>/...`), empurrado antes da integração; um
   commit de preservação local, sozinho, não autoriza a adoção, e o ref de adoção
   aponta para esse HEAD. WIP não commitado nunca fica só no diretório.
4. **WIP alheio é dado, não lixo.** Antes de remover qualquer worktree ou branch,
   o ref de preservação precisa existir **no forge** (`preserve/<data>/<worktree>`)
   e estar ligado ao item do tracker e ao manifesto com o worktree e o HEAD exatos.
   Manifesto local, sozinho, não autoriza retirada; sem o ref autorizado, a lane
   permanece.
5. **Mudança compartilhada é PR.** Arquivos globais (`AGENTS.md`, governança,
   `dev`, locks) mudam por PR com review; nenhuma sessão os reescreve direto.
6. **Locks são compartilhados.** O gate de admissão e os locks de infra
   (`flext-infra.lock`, `.beads`) não são burlados; espera-se a vez ou pede-se ao
   operador.
7. **Fim de lane.** Ao terminar, a branch é empurrada, o manifesto atualizado e a
   worktree só é retirada depois de `PRESERVED`/`CLEAN`. Lane ativa = bead
   `in_progress`.
8. **Conflito de autoridade** vira pergunta precisa ao operador; o resto prossegue.
