---
description: Varredura de lanes e worktrees da frota — preservação, conclusão e zero dangling.
capsule_summary: |
  Toda lane vive num worktree com dono. Antes de remover, a lane é preservada
  no origin do repo (ref `refs/heads/preserve/<data>/<repo>-<worktree>-<sha8>`) e
  registrada no manifesto. Remover só o que o operador declarou concluído ou
  obsoleto; workspace, locked, processo vivo e bead em progresso nunca são
  removidos sem decisão explícita. Uma varredura por vez na frota e por repo.
  Toda conclusão passa por PR com bead; nenhuma branch fica dangling. Bitbucket
  só muda por ordem explícita.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:personal"]'
---

# [R0029] Varredura de lanes e worktrees

Uma lane é um worktree com branch e dono. A frota só chega a zero dangling se
cada lane for preservada, concluída e registrada; apagar sem preservar é perda
de trabalho.

1. **Dono.** A sessão que cria ou reivindica a lane é dona dela até o land, a
   conclusão declarada ou a adoção registrada. Nenhuma sessão remove lane ativa
   de outra.
2. **Preservação primeiro.** Toda lane recebe um ref
   `refs/heads/preserve/<data>/<repo>-<worktree>-<sha8>` no origin do repo,
   com o HEAD e, se sujo, um commit de preservação da árvore de trabalho
   (incluindo não rastreados não ignorados), criado por índice temporário. O
   ref é verificado por `ls-remote` antes de qualquer remoção. O manifesto do
   dia fica em `~/agents/.reports/fleet-sweep/` e é publicado como
   `preserve/<data>/_manifest`.
3. **Exceções ativas.** Nunca remover: o workspace principal, worktree locked,
   worktree com processo vivo cujo cwd esteja dentro, lane com bead em
   progresso, ou lane que o operador não declarou concluída. Dirty e commit
   único são trabalho; só saem com a declaração de conclusão/obsolescência do
   operador, depois da preservação.
4. **Lock de colisão.** Uma varredura por vez na frota: `flock` em
   `~/.local/state/fleet-sweep.lock`. Uma por repo por vez: `flock` no
   `git-common-dir` do repo. Durante a janela, nenhuma sessão cria lane nova no
   repo sem avisar no bead de coordenação do rig. Sessão fora do registry gc é
   alcançada por bead, nunca por suposição.
5. **Conclusão via PR e bead.** Toda lane com trabalho a integrar termina em PR
   no GitHub do repo, com o bead e o que falta no corpo. Lane sem conteúdo
   único é fechada com o motivo e o ref preservado. Nenhuma branch fica
   dangling: ou merged, ou closed com registro.
6. **Remoção.** `git worktree remove` sem `--force` para lane limpa; para lane
   suja já declarada obsoleta e preservada, `--force` é permitido. Apagar a
   branch só quando não é usada por outro worktree e está contida na integração
   ou declarada obsoleta.
7. **Forge.** Bitbucket só é alterado por ordem explícita do operador. O GitHub
   é o forge das PRs e do archive de preservação.
8. **Ordem.** Fechar o projeto em foco antes de abrir o próximo; a frota segue
   `algar-oud-mig`, `flext` e submodules, `datacosmos`, `ai-hub`, `agents`,
   depois os demais. O fechamento só é declarado com o censo do dia e o
   manifesto publicados.
