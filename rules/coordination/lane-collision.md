---
description: Uma sessão trabalha em uma única lane; nunca edita a worktree, o branch ou o WIP de outra sessão
capsule_summary: |
  Uma sessão = uma lane = um bead + uma worktree própria. Identidade
  `wip/<bead-id>` e worktree `~/<project>-wip-<bead-id>`; o bead é reivindicado
  antes de editar. O checkout primário e `dev` são só integração: mudanças entram
  por PR/merge, nunca por edição direta. Não editar, resetar, stashar ou forçar
  push na lane de outra sessão. Adoção por merge sem fast-forward. Worktree/branch só é
  removida pelo dono e após constar preservada no manifesto. Gate de admissão e
  locks compartilhados não são burlados. Toda execução de agente, sessão ou subagente
  roda com nice ≥ 10 e paralelismo nunca acima de 4; mais só pedindo ao operador com o
  motivo.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:both"]'
---

# [R0007] Colisão entre sessões

O operador exige que as sessões trabalhem sem colidir. A unidade de trabalho é a
**lane**: um bead, um branch, uma worktree, uma sessão.

1. **Uma sessão, uma lane.** A sessão edita apenas a própria worktree. O checkout
   primário e o branch `dev` são de integração: mudanças entram por pull request e
   merge, nunca por edição direta no workspace compartilhado.
2. **Identidade**. Com o tracker selecionado e disponível, branch `wip/<bead-id>`;
   worktree `~/<project>-wip-<bead-id>`; sem ele, o assunto no lugar de `<bead-id>`.
   Com o tracker selecionado e disponível, a lane só começa com a operação
   **atômica e escopada por sessão** do tracker, nomeando o bead (o claim do bead,
   com a identidade da sessão), e depois de consultar o manifesto de lanes
   preservadas. Um claim genérico, sem bead ou sem sessão, não prova posse. Sem o
   tracker selecionado e disponível, a lane parte do branch nomeado pelo assunto,
   depois de consultar o mesmo manifesto de lanes preservadas, com o PR e os
   recibos de Git/PR/CI como evidência.
3. **Nunca tocar lane alheia.** Não editar, `reset --hard`, `stash`, `checkout` ou
   force-push em branch/worktree de outra sessão. Adoção exige
   **prova medida de que a sessão dona parou** (claim/lease inativo, sem processo vivo),
   transferência de posse no tracker, captura do WIP não commitado da dona (commitado e
   preservado no forge, ou comprovadamente limpo) e integração pela
   [doutrina de entrega](../workflow/agent-delivery-doctrine.md); nunca se adota um
   snapshot parcial de dono vivo nem se deixa WIP não commitado para trás. Antes da
   integração, todo WIP da dona está capturado em commit: o merge transfere apenas
   commits, então toda alteração não commitada é preservada primeiro em ref autorizado
   no forge (`preserve/<data>/...`), empurrado antes da integração; um commit de
   preservação local, sozinho, não autoriza a adoção, e o ref de adoção aponta para esse
   HEAD. WIP não commitado nunca fica só no diretório.
4. **WIP alheio é dado, não lixo.** Antes de remover qualquer worktree ou branch,
   o ref de preservação precisa existir **no forge** (`preserve/<data>/<worktree>`)
   e estar ligado ao item do tracker e ao manifesto com o worktree e o HEAD exatos.
   Manifesto local, sozinho, não autoriza retirada; sem o ref autorizado, a lane
   permanece.
5. **Mudança compartilhada é PR.** Arquivos globais (`AGENTS.md`, governança,
   `dev`, locks) mudam por PR com review; nenhuma sessão os reescreve direto.
6. **Locks são compartilhados.** Respeite o gate de admissão e os locks da
   infraestrutura e do tracker. Aguarde a vez ou consulte o operador.
7. **Fim de lane.** A lane ativa mantém o bead `in_progress`. O comando de
   encerramento da aplicação coordena PR, branches, worktree, manifesto e bead
   no mesmo ciclo obrigatório.
   - Publique a branch e atualize o manifesto. Antes de qualquer retirada, prove
     a preservação no forge. Para branch local sem cópia remota, publique o HEAD
     no namespace de preservação declarado pelo repositório. Confirme no forge
     a referência e o SHA exatos do item 4. Sem essa prova, mantenha a lane.
   - Integre o PR na ponta por merge sem fast-forward. Só a autoridade de merge
     administrativo pode preservar conteúdo já superado por **merge-null** em
     lane própria. Essa autoridade usa o orquestrador para comparar a árvore do
     commit de merge (`HEAD`) com a da ponta remota atualizada
     (`origin/<integração>`). Só ela pode autorizar a publicação, com
     igualdade comprovada (código de saída 0). Diferença (1), erro ou ausência
     de resultado bloqueiam a publicação.
   - Antes de contar ou retirar branches, atualize as referências remotas, descarte
     referências obsoletas e sincronize a base local apenas por fast-forward.
     Em caso de divergência, preserve primeiro os commits locais.
   - O orquestrador verifica se o SHA da branch é ancestral da ponta remota
     de integração. Só o resultado afirmativo (código de saída 0) permite
     retirar a branch integrada no SHA verificado. Qualquer outro resultado ou
     mudança de SHA bloqueia a remoção local e remota, inclusive forçada.
     Retire a worktree apenas com `PRESERVED` ou `CLEAN`.
   - Registre comando, diretório, código de saída e SHA no bead e feche-o com
     a entrega comprovada. Se o tracker estiver indisponível, mantenha o item
     aberto e a evidência no PR até completar o encerramento.
8. **Conflito de autoridade** vira pergunta precisa ao operador; o resto prossegue.
