# Execução de plano com gitflow

Procedimento padrão para executar qualquer ação de plano até o fim nas classes de
trabalho épico, hotfix e bugfix, apoiada pelo Gas City quando selecionado, com
acompanhamento no Beads e subagentes por fatia. Cada fato mora no seu dono; este
arquivo só ordena a execução e aponta para ele.

- Classe de trabalho e tracker: `rules/workflow/beads-traceability.md`.
- Branch, PR, merge e aposentadoria: `rules/git/gitflow-branch-pr.md`.
- Lane mecânica: `$lane-landing-cycle`. Coordenação entre atores:
  `$fleet-lane-discipline`.
- Gas City: `$gc-work` (beads), `$gc-dispatch` (formulas, convoys), `$gc-mail` (mail).
- Delegação: `$dispatch-agent`. Contexto: `$focus-recovery`. Fechamento:
  `$release-closeout`.

## Ciclo do plano

1. **Bead/épico.** Funcionalidade nova tem bead de épico com o plano completo e uma bead
   filha por fase; bugfix e hotfix são beads de raiz, sem pai épico. Leia o plano
   aprovado como contrato (escopo, critérios de saída, stop condition) e reivindique a
   bead da fase antes do primeiro efeito.
2. **Lane/worktree.** Uma bead = uma lane = uma worktree e branch `wip/<bead-id>`,
   cortada da ponta de integração; o checkout primário e a branch de integração só
   recebem merge. Ao retomar, mescle a ponta com `--no-ff` antes de qualquer outro
   passo.
3. **Fatias pequenas.** Divida a fase em fatias que validem algo observável e caibam num
   handoff de subagente. Cada fatia tem gate estreito; a fase tem o gate completo.
4. **PR por fase.** Commite só a fatia por paths explícitos, publique e abra o PR contra
   a integração. CI de integração verde no head exato, review resolvido.
5. **Merge e prova pós-merge.** Atualize o checkout de integração ao SHA mesclado, rode
   de novo o runtime público e os gates afetados nessa revisão, e só então feche a bead
   com evidência decisiva e comece a próxima fase.
6. **Fim do plano.** Repita a prova pós-merge para o escopo inteiro no SHA final antes
   de fechar a bead de épico.

## Variantes

- **Épico.** Multi-fase, uma fase mesclada antes da próxima; o épico fecha só com todos
  os filhos fechados e a prova final do plano. O Gas City coordena o épico como convoy e
  a formula `implement` coloca a lane.
- **Hotfix.** Urgente, ciclo acelerado na ponta de integração, escopo mínimo (documento
  ou correção crítica), uma bead, uma lane curta, um PR, prova pós-merge imediata.
- **Bugfix.** Worktree dedicado, ciclo curto: reproduza o defeito, corrija no dono,
  revalide o mesmo ponto de entrada, PR, merge e fechamento com evidência; ligue ao
  trabalho que o descobriu com `discovered-from:<bead>`.

## Gas City e Beads

Beads e Gas City só onde explicitamente selecionados. `ai-hub run -- bd ready` mostra
o pronto; `ai-hub run -- bd update --claim` ou `gc hook --claim` reivindica com a
identidade da sessão; `ai-hub run -- bd close` exige prova. `gc mail` leva decisões, handoffs e bloqueios na thread de
campanha; estado único nunca vive só no mail. As mensagens são de `$gc-work`, as
formulas e convoys de `$gc-dispatch`, o protocolo de mail de `$gc-mail`.

## Acompanhamento até o fim

- Mantenha o objetivo e o cursor do plano em até 4k tokens: fase atual, próximo passo e
  ponteiros de evidência (bead, SHA, `path:linha`). O detalhe vive na bead, no plano e
  nos arquivos.
- Uma fatia por subagente: handoff com repositório, checkout, branch, revisão, paths
  graváveis, exclusões, resultado esperado e gate de aceite. O pai mantém objetivo,
  review, merge, tracker e fechamento; o worker nunca publica nem mescla.
- Falha de subagente volta ao dono; após duas falhas nos gates, um agente novo um tier
  acima. Pressão de contexto segue as três marcas de `$focus-recovery`.
- Nenhuma fase fecha sem o ciclo inteiro; nada começa ao lado dela; nenhum vermelho é
  herdado pela próxima.
