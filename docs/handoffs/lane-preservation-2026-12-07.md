# Lane preservation — 2026-12-07

<!-- TOC START -->

- [Revalidação documental — 2026-12-08](#revalidacao-documental-2026-12-08)
- [Resumo](#resumo)
- [Manifesto ai-hub (worktree/branch/HEAD/dirty)](#manifesto-ai-hub-worktreebranchheaddirty)
- [Manifesto flext](#manifesto-flext)
- [Manifesto agents](#manifesto-agents)

<!-- TOC END -->

Preservação integral antes da poda. Cada worktree suja foi commitada e empurrada em
`preserve/2026-12-07/<worktree>`; as primárias em
`preserve/2026-12-07/<projeto>-primary`; branches únicas em
`preserve/2026-12-07/branch-<nome>`.

## Revalidação documental — 2026-12-08

Versão 1.1 · Autor: Marlon Costa <marlon.costa@datacosmos.com.br> — Datacosmos.

O relato de T0 e as tabelas abaixo permanecem como registro histórico. A recontagem das
linhas cuja coluna `branch` é `HEAD` diverge do resumo:

| Projeto | Detached declarados em T0 | Linhas `HEAD` no manifesto |
| ------- | ------------------------- | -------------------------- |
| ai-hub  | 12                        | 11                         |
| flext   | 7                         | 6                          |
| agents  | 3                         | 2                          |
| Total   | 22                        | 19                         |

As tabelas contêm, respectivamente, 172, 114 e 26 worktrees. Sem o recibo original da
coleta e da verificação de refs, a diferença de três detached permanece não
reconciliada. Ela não demonstra perda de commits nem permite substituir o T0 declarado
por 19. A afirmação de alcance no `origin` pertence ao relato original; não foi
reexecutada nesta revisão. Antes de qualquer retirada, o dono deve reconciliar o recibo
e provar cada HEAD contra refs atuais, conforme
[gitflow](https://github.com/datacosmos-br/agents/blob/dev/rules/git/gitflow-branch-pr.md).
Este registro não é um censo atual nem autorização de remoção.

## Resumo

| Projeto           | Linhas no manifesto (T0) | Sujas (T0) | Detached (T0) | Preservadas                | Removidas                     | Restantes                  |
| ----------------- | ------------------------ | ---------- | ------------- | -------------------------- | ----------------------------- | -------------------------- |
| ai-hub            | 172                      | 65         | 12            | 47 worktrees + 77 branches | 140 worktrees, 64+77 branches | 33 worktrees, 36 branches  |
| flext             | 114                      | 113        | 7             | 111 worktrees + primária   | 32 worktrees, 143 branches    | 82 worktrees, 100 branches |
| agents            | 26                       | 6          | 3             | 5 worktrees + primária     | 6 worktrees                   | 13 worktrees, 17 branches  |
| code-review-graph | 43                       | 28         | 0             | 28 worktrees + primária    | 20 worktrees                  | 23 worktrees, 33 branches  |
| dataop            | 7                        | 0          | 0             | primária                   | 0                             | 7 worktrees, 14 branches   |
| cosmos-docgen     | 5                        | 0          | 0             | primária                   | 0                             | 5 worktrees, 7 branches    |
| odoo              | 2                        | 0          | 0             | primária                   | 0                             | 1 worktree, 4 branches     |
| cliproxy          | 2                        | 1          | 0             | 1 worktree + primária      | 1 worktree                    | 1 worktree, 9 branches     |

**Notas de contagem.** O manifesto é um retrato em T0, anterior à poda; a coluna "Sujas"
é o estado em T0, não pós-preservação. A poda rodou depois, então uma worktree criada
nesse intervalo aparece nas "Restantes" sem estar no T0 (172 T0 → 140 removidas + 33
restantes = 173).

**Detached HEADs — relato original não reconciliado.** Todos os 22 detached (12 ai-hub,
7 flext, 3 agents) foram verificados com
`git for-each-ref --contains <sha> refs/remotes/origin` e
**já estão alcançáveis no origin**; nenhum commit detached ficou sem ref. A chave única
de um ref de preservação é `sha256(caminho canônico)[:12]`; as refs de branch usam o
nome sanitizado e a primária não é empurrada, então `flext`/`agents` não colidem.

**Branches únicas preservadas no fechamento:** 63 em `preserve/2026-12-07/branch-*`.
**Worktrees merged removidas no fechamento:** 35.

## Manifesto ai-hub (worktree/branch/HEAD/dirty)

| worktree                                                                            | branch                                             | HEAD      | dirty |
| ----------------------------------------------------------------------------------- | -------------------------------------------------- | --------- | ----- |
| /home/marlonsc/ai-hub                                                               | dev                                                | 600089586 | 0     |
| /home/marlonsc/.local/share/kilo/worktree-pool/ai-hub-32f62a8912b7/cedar-farm       | HEAD                                               | 8361d34e6 | 0     |
| /home/marlonsc/.local/share/kilo/worktree-pool/ai-hub-32f62a8912b7/placid-astronomy | placid-astronomy                                   | b17142822 | 0     |
| /home/marlonsc/ai-hub-best                                                          | integration/best                                   | d996b11ba | 0     |
| /home/marlonsc/ai-hub-dev                                                           | wip/aihub-dtsbf                                    | efb28a764 | 16    |
| /home/marlonsc/ai-hub-int                                                           | feat/class-allocation                              | 9b4842980 | 3     |
| /home/marlonsc/ai-hub-integrate-all                                                 | integration/all-20261202                           | 014c84c4d | 0     |
| /home/marlonsc/ai-hub-pr2109-sync                                                   | HEAD                                               | 66aa409f0 | 0     |
| /home/marlonsc/ai-hub-pr2258                                                        | HEAD                                               | 833aceca3 | 0     |
| /home/marlonsc/ai-hub-wip-2196-rest-merge                                           | HEAD                                               | aee40f425 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-09l6o                                               | wip/aihub-09l6o                                    | bd382cb4a | 0     |
| /home/marlonsc/ai-hub-wip-aihub-0bvi1                                               | wip/aihub-0bvi1                                    | 4136df9db | 0     |
| /home/marlonsc/ai-hub-wip-aihub-0uai1                                               | wip/aihub-0uai1                                    | d4a8ad6ab | 0     |
| /home/marlonsc/ai-hub-wip-aihub-0w7j2                                               | wip/aihub-0w7j2                                    | aa1b8ddca | 0     |
| /home/marlonsc/ai-hub-wip-aihub-11f4e                                               | wip/aihub-11f4e                                    | 41a5d966a | 0     |
| /home/marlonsc/ai-hub-wip-aihub-11f4e-acceptance-fix                                | fix/aihub-acceptance-11f4e                         | cd97677b5 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-230ug                                               | wip/aihub-230ug                                    | 9fbc65ddf | 0     |
| /home/marlonsc/ai-hub-wip-aihub-296uc                                               | wip/aihub-296uc                                    | eacc2f4ac | 0     |
| /home/marlonsc/ai-hub-wip-aihub-30ptc                                               | wip/aihub-30ptc                                    | 648efbf72 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-3faxp                                               | wip/aihub-3faxp                                    | 51e6a52ba | 0     |
| /home/marlonsc/ai-hub-wip-aihub-3wcpi                                               | wip/aihub-3wcpi                                    | b2730786d | 2     |
| /home/marlonsc/ai-hub-wip-aihub-4bcaa                                               | wip/aihub-4bcaa                                    | 2636692f9 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-4dqma                                               | wip/aihub-4dqma                                    | 9f59549c0 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-4o1oe                                               | wip/aihub-4o1oe                                    | dd408909d | 0     |
| /home/marlonsc/ai-hub-wip-aihub-58ugx                                               | wip/aihub-58ugx                                    | aef175251 | 3     |
| /home/marlonsc/ai-hub-wip-aihub-5boad                                               | wip/aihub-5boad                                    | 09e06b0c0 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-5cysr                                               | wip/aihub-5cysr                                    | 436a203c8 | 1     |
| /home/marlonsc/ai-hub-wip-aihub-66fq1                                               | wip/aihub-66fq1                                    | 300730407 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-6k0rr                                               | wip/aihub-6k0rr                                    | a086d6c7e | 0     |
| /home/marlonsc/ai-hub-wip-aihub-73ka4.4.4                                           | wip/aihub-73ka4.4.4                                | 678e37237 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-73ka4.4.6                                           | wip/aihub-73ka4.4.6                                | 9cc0fe47c | 0     |
| /home/marlonsc/ai-hub-wip-aihub-73ka4.4.8                                           | wip/aihub-73ka4.4.8                                | 68b267f7c | 0     |
| /home/marlonsc/ai-hub-wip-aihub-73ka4.7.1                                           | wip/aihub-73ka4.7.1                                | b6df19b7a | 0     |
| /home/marlonsc/ai-hub-wip-aihub-73ka4.7.2                                           | wip/aihub-73ka4.7.2                                | e28623096 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-73ka4.7.3                                           | wip/aihub-73ka4.7.3                                | fd90687ea | 0     |
| /home/marlonsc/ai-hub-wip-aihub-73ka4.7.4                                           | wip/aihub-73ka4.7.4                                | 6911fb261 | 1     |
| /home/marlonsc/ai-hub-wip-aihub-83ols                                               | wip/aihub-83ols                                    | 2728ec0ae | 2     |
| /home/marlonsc/ai-hub-wip-aihub-8enru                                               | wip/aihub-8enru                                    | 601bc7584 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-95zei                                               | wip/aihub-95zei                                    | 40058c988 | 3     |
| /home/marlonsc/ai-hub-wip-aihub-96s3s                                               | wip/aihub-96s3s                                    | 8b06f0505 | 9     |
| /home/marlonsc/ai-hub-wip-aihub-9b1xr                                               | wip/aihub-9b1xr                                    | f534a96ad | 0     |
| /home/marlonsc/ai-hub-wip-aihub-9g9cw                                               | wip/aihub-9g9cw                                    | 0546461f0 | 6     |
| /home/marlonsc/ai-hub-wip-aihub-9q72a                                               | wip/aihub-9q72a                                    | 500a33eba | 1     |
| /home/marlonsc/ai-hub-wip-aihub-9q72a-dedupe                                        | HEAD                                               | 7e05e2e3a | 0     |
| /home/marlonsc/ai-hub-wip-aihub-aljek                                               | wip/aihub-aljek                                    | 918339600 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-aotmr.1                                             | wip/aihub-aotmr.1                                  | 94b63fbb7 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-aufny                                               | wip/aihub-aufny                                    | b7a3febbe | 2     |
| /home/marlonsc/ai-hub-wip-aihub-b1o1u                                               | wip/aihub-b1o1u                                    | af30ee249 | 1     |
| /home/marlonsc/ai-hub-wip-aihub-bg9on                                               | wip/aihub-bg9on                                    | fe563f59f | 0     |
| /home/marlonsc/ai-hub-wip-aihub-btkam                                               | wip/aihub-btkam                                    | acfeea998 | 5     |
| /home/marlonsc/ai-hub-wip-aihub-c4ep8                                               | wip/aihub-c4ep8                                    | 3c78fa017 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-cgai0                                               | wip/aihub-cgai0                                    | e673af8d0 | 14    |
| /home/marlonsc/ai-hub-wip-aihub-cgqnc                                               | wip/aihub-cgqnc                                    | a73376fdc | 3     |
| /home/marlonsc/ai-hub-wip-aihub-d3nz2                                               | wip/aihub-d3nz2                                    | 2da145862 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-dlizr                                               | wip/aihub-dlizr                                    | 2fbcae9e0 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-e0wv8.3                                             | wip/aihub-e0wv8.3                                  | 58518f2ad | 0     |
| /home/marlonsc/ai-hub-wip-aihub-e0wv8.8                                             | wip/aihub-e0wv8.8                                  | a7990cb91 | 6     |
| /home/marlonsc/ai-hub-wip-aihub-elqx8                                               | wip/aihub-elqx8                                    | f81dc6c31 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-encbm                                               | wip/aihub-encbm                                    | 9e3d507a5 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-eqd8j                                               | wip/aihub-eqd8j-crg-watch-activate                 | 7088244e4 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-fbow2                                               | wip/aihub-fbow2                                    | d38e6d6b3 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-frwaw                                               | wip/aihub-frwaw                                    | 520ad2192 | 4     |
| /home/marlonsc/ai-hub-wip-aihub-g6n0j                                               | wip/aihub-g6n0j                                    | 8ed71a630 | 5     |
| /home/marlonsc/ai-hub-wip-aihub-g6n0j.1                                             | wip/aihub-g6n0j.1                                  | a1d3b7b97 | 2     |
| /home/marlonsc/ai-hub-wip-aihub-glrv4                                               | wip/aihub-glrv4                                    | 86850c0d6 | 15    |
| /home/marlonsc/ai-hub-wip-aihub-gr3id                                               | wip/aihub-gr3id                                    | d58e94518 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-h0esp                                               | wip/aihub-h0esp                                    | 0b616f6a1 | 3     |
| /home/marlonsc/ai-hub-wip-aihub-h1ld1                                               | wip/aihub-h1ld1                                    | e071aab12 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-hqiij                                               | wip/aihub-hqiij                                    | f147401c2 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-hsjm6                                               | wip/aihub-hsjm6                                    | 54fcad0e8 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-i5vcu                                               | wip/aihub-i5vcu                                    | eff7e7bfb | 2     |
| /home/marlonsc/ai-hub-wip-aihub-ijrx7                                               | wip/aihub-ijrx7                                    | 32862340e | 0     |
| /home/marlonsc/ai-hub-wip-aihub-j6sr6                                               | fix/aihub-j6sr6-maintain-skip-unattributed         | 587e6aadf | 3     |
| /home/marlonsc/ai-hub-wip-aihub-ju3yf                                               | wip/aihub-ju3yf                                    | 7015c67f3 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-kcz44                                               | fix/aihub-kcz44-native-dotenv                      | 98332b165 | 9     |
| /home/marlonsc/ai-hub-wip-aihub-lreez                                               | wip/aihub-lreez                                    | 7790b206e | 0     |
| /home/marlonsc/ai-hub-wip-aihub-luruh                                               | wip/aihub-luruh                                    | ca02cb934 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-lyf1n                                               | wip/aihub-lyf1n                                    | 3d77a72e3 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-m7edi                                               | wip/aihub-m7edi                                    | 2728ec0ae | 7     |
| /home/marlonsc/ai-hub-wip-aihub-mm7vh                                               | wip/aihub-mm7vh                                    | eeb65678c | 3     |
| /home/marlonsc/ai-hub-wip-aihub-mytge                                               | wip/aihub-mytge                                    | 82a69c19c | 15    |
| /home/marlonsc/ai-hub-wip-aihub-na50o                                               | wip/aihub-na50o                                    | 5b7f29cfa | 0     |
| /home/marlonsc/ai-hub-wip-aihub-nhwko                                               | wip/aihub-nhwko                                    | ce9118fc9 | 6     |
| /home/marlonsc/ai-hub-wip-aihub-nxocy                                               | wip/aihub-nxocy                                    | 35a5f47ca | 0     |
| /home/marlonsc/ai-hub-wip-aihub-o2e4d                                               | wip/aihub-o2e4d                                    | 8361d34e6 | 1     |
| /home/marlonsc/ai-hub-wip-aihub-o7775                                               | wip/aihub-o7775                                    | 2e98fc466 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-om5gd                                               | wip/aihub-om5gd                                    | 4df8815e2 | 17    |
| /home/marlonsc/ai-hub-wip-aihub-ovoj8                                               | wip/aihub-ovoj8                                    | 090ae36de | 10    |
| /home/marlonsc/ai-hub-wip-aihub-pogvg                                               | wip/aihub-pogvg                                    | 160abf0af | 0     |
| /home/marlonsc/ai-hub-wip-aihub-pt72e                                               | wip/aihub-pt72e                                    | e8d491b15 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-pzcec                                               | wip/aihub-pzcec                                    | e83d14586 | 69    |
| /home/marlonsc/ai-hub-wip-aihub-qdem9                                               | wip/aihub-qdem9                                    | 4df8815e2 | 13    |
| /home/marlonsc/ai-hub-wip-aihub-qx6f5                                               | wip/aihub-qx6f5                                    | 048d8c1e7 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-r692i                                               | wip/aihub-r692i                                    | f654073ec | 0     |
| /home/marlonsc/ai-hub-wip-aihub-rm1h3                                               | wip/aihub-rm1h3                                    | b7a3febbe | 42    |
| /home/marlonsc/ai-hub-wip-aihub-ro5h0                                               | wip/aihub-ro5h0                                    | 538327445 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-rxq7d                                               | wip/aihub-rxq7d                                    | 54070689d | 24    |
| /home/marlonsc/ai-hub-wip-aihub-s14ow                                               | wip/aihub-s14ow                                    | 817ac468b | 0     |
| /home/marlonsc/ai-hub-wip-aihub-s4m37                                               | wip/aihub-s4m37                                    | 8bf33a58f | 0     |
| /home/marlonsc/ai-hub-wip-aihub-s67c6                                               | wip/aihub-s67c6                                    | fb0207986 | 2     |
| /home/marlonsc/ai-hub-wip-aihub-sf1n8                                               | wip/aihub-sf1n8                                    | 50b03d837 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-sfzxn                                               | wip/aihub-sfzxn                                    | a73376fdc | 14    |
| /home/marlonsc/ai-hub-wip-aihub-sw4xe                                               | wip/aihub-sw4xe                                    | d5b328015 | 2     |
| /home/marlonsc/ai-hub-wip-aihub-trd8j                                               | wip/aihub-trd8j                                    | 3565e3445 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-tsc0e-docs                                          | wip/aihub-tsc0e-docs                               | b7a3febbe | 1     |
| /home/marlonsc/ai-hub-wip-aihub-ty7fa                                               | wip/aihub-ty7fa                                    | 1e1d83638 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-u2s7m                                               | wip/aihub-u2s7m                                    | 9e41ee616 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-u2zpg                                               | wip/aihub-u2zpg                                    | 02aa79aa8 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-vkb1j.46.12                                         | wip/aihub-vkb1j.46.12                              | 487546c1b | 0     |
| /home/marlonsc/ai-hub-wip-aihub-wathf                                               | wip/aihub-wathf                                    | 520ad2192 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-wtata                                               | wip/aihub-wtata                                    | a75c63989 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-x8sca                                               | wip/aihub-x8sca                                    | 520ad2192 | 10    |
| /home/marlonsc/ai-hub-wip-aihub-xe6ld                                               | wip/aihub-xe6ld                                    | 2eebf190c | 12    |
| /home/marlonsc/ai-hub-wip-aihub-xyuai                                               | wip/aihub-xyuai                                    | b17142822 | 3     |
| /home/marlonsc/ai-hub-wip-aihub-yiagx                                               | wip/aihub-yiagx                                    | f4b7a1fb0 | 0     |
| /home/marlonsc/ai-hub-wip-aihub-yyu62                                               | wip/aihub-yyu62                                    | 4353c2a8f | 0     |
| /home/marlonsc/ai-hub-wip-aihub-z2t1u                                               | wip/aihub-z2t1u                                    | c1af2dc2b | 0     |
| /home/marlonsc/ai-hub-wip-aihub-zg8hv.1                                             | wip/aihub-zg8hv.1                                  | dcc54127d | 30    |
| /home/marlonsc/ai-hub-wip-aihub-zg8hv.2                                             | wip/aihub-zg8hv.2                                  | c30309c61 | 0     |
| /home/marlonsc/ai-hub-wip-anchor                                                    | fix/wip-member-lane-anchor-20261203                | 732904883 | 0     |
| /home/marlonsc/ai-hub-wip-crg-seed                                                  | fix/crg-seed-profile                               | 01b0430f3 | 0     |
| /home/marlonsc/ai-hub-wip-cutover-order                                             | fix/proxy-cutover-before-dependents-20261203       | 4e0959225 | 0     |
| /home/marlonsc/ai-hub-wip-dc4                                                       | deps/cliproxy-8.1.8-dc4-20261203                   | 1d9ce37c4 | 0     |
| /home/marlonsc/ai-hub-wip-dc6                                                       | deps/cliproxy-8.1.8-dc6-20261203                   | 5381ff644 | 0     |
| /home/marlonsc/ai-hub-wip-dc7                                                       | deps/cliproxy-8.1.8-dc7-20261203                   | fb5401d2e | 0     |
| /home/marlonsc/ai-hub-wip-dc8                                                       | deps/cliproxy-8.1.8-dc8-20261203                   | 9b4d4e481 | 0     |
| /home/marlonsc/ai-hub-wip-dev-local-20261202                                        | wip/dev-local-20261202                             | c3b0951c8 | 0     |
| /home/marlonsc/ai-hub-wip-glob                                                      | perf/host-mise-glob-20261203                       | 96e573c2e | 0     |
| /home/marlonsc/ai-hub-wip-integration-tail                                          | wip/aihub-e0j43                                    | c92bf1692 | 0     |
| /home/marlonsc/ai-hub-wip-mergedthreads                                             | wip/aihub-merged-threads                           | 33ce74933 | 2     |
| /home/marlonsc/ai-hub-wip-mise                                                      | deps/mise-2026.12.1-20261203                       | dd38a7e8e | 0     |
| /home/marlonsc/ai-hub-wip-model-pipeline-v20                                        | wip/aihub-02nnc                                    | 5c39a6c14 | 0     |
| /home/marlonsc/ai-hub-wip-proxy-preflight                                           | fix/proxy-repairable-preflight-20261203            | 26da99a6d | 4     |
| /home/marlonsc/ai-hub-wip-race                                                      | fix/pipeline-credential-race-20261203              | fdbab18e4 | 0     |
| /home/marlonsc/ai-hub-wip-recover                                                   | fix/pipeline-recover-refused-base-20261203         | b3fd4fe22 | 0     |
| /home/marlonsc/ai-hub-wip-republish                                                 | fix/pipeline-republish-refused-generation-20261203 | 81c40ca94 | 0     |
| /home/marlonsc/ai-hub-wip-review-threads                                            | fix/merged-review-threads-20261202                 | ab8ba85df | 0     |
| /home/marlonsc/ai-hub-wip-void                                                      | fix/pipeline-void-stale-candidate-20261203         | 5c80b225f | 0     |
| /home/marlonsc/ai-hub-worktrees/accel-rule                                          | wip/aihub-accel-rule                               | e1882f1f0 | 0     |
| /home/marlonsc/ai-hub-worktrees/agents-rule-pin                                     | chore/agents-expected-errors-pin                   | 8d29b9c0b | 6     |
| /home/marlonsc/ai-hub-worktrees/dc-revisor                                          | feat/opencode-dc-revisor-20261203                  | 27c933ff9 | 0     |
| /home/marlonsc/ai-hub-worktrees/devfix-inventory                                    | fix/aihub-inventory-sorted-insert                  | 1aa4dd5a6 | 0     |
| /home/marlonsc/ai-hub-worktrees/docs-markdown-fix                                   | fix/docs-markdown-handoff                          | 8d29b9c0b | 4     |
| /home/marlonsc/ai-hub-worktrees/integration-fast                                    | chore/agents-pin-docs                              | e4cf83747 | 0     |
| /home/marlonsc/ai-hub-worktrees/pin-tip                                             | chore/agents-pin-tip                               | a73376fdc | 14    |
| /home/marlonsc/ai-hub-wt-2258                                                       | wip/aihub-four-lanes-20261207                      | 600089586 | 0     |
| /home/marlonsc/ai-hub-wt-mise-pin                                                   | fix/mise-pin-2026-12-1                             | e87c6f203 | 0     |
| /home/marlonsc/ai-hub/.claude/worktrees/agent-a9ac52bb914829552                     | wip/aihub-ltklm                                    | e23445907 | 0     |
| /home/marlonsc/ai-hub/.claude/worktrees/bypass-extermination-4084a4                 | claude/bypass-extermination-4084a4                 | 7ce5b092a | 4     |
| /home/marlonsc/ai-hub/.claude/worktrees/elated-gagarin-994ab5                       | HEAD                                               | 40058c988 | 0     |
| /home/marlonsc/ai-hub/.claude/worktrees/forge-governance-capability-ffff69          | claude/zen-thompson-f907b1                         | ee420918d | 4     |
| /home/marlonsc/ai-hub/.claude/worktrees/modest-meninsky-591d2e                      | claude/modest-meninsky-591d2e                      | d125d0d97 | 11    |
| /home/marlonsc/ai-hub/.claude/worktrees/pensive-swartz-8cb2bd                       | claude/hotfix-wip-open-434294                      | efb28a764 | 7     |
| /home/marlonsc/ai-hub/.claude/worktrees/status-pydantic-r2-d1b1a6                   | claude/r2-2-roundtrips                             | 4d8e6ef37 | 1     |
| /home/marlonsc/ai-hub/worktrees/agent-revalidate                                    | fix/agent-revalidate-20261201                      | 9612223ef | 5     |
| /home/marlonsc/tmp/aihub-2110                                                       | HEAD                                               | 83af1dcdd | 0     |
| /home/marlonsc/tmp/aihub-2113                                                       | wip/hardening-20261201                             | cffd5dea7 | 1     |
| /home/marlonsc/tmp/aihub-baseline                                                   | HEAD                                               | c64e99d52 | 1     |
| /home/marlonsc/tmp/aihub-devcheck                                                   | HEAD                                               | 9612223ef | 4     |
| /home/marlonsc/tmp/aihub-merge                                                      | integration/all-merged                             | c061433fe | 0     |
| /home/marlonsc/tmp/aihub-nextfix                                                    | HEAD                                               | ef3d59e10 | 1     |
| /home/marlonsc/tmp/aihub-ondev                                                      | HEAD                                               | 9612223ef | 15    |
| /home/marlonsc/tmp/opencode/aihub-integrate                                         | integrate/aihub-2tche                              | f73d6cf04 | 10    |
| /home/marlonsc/tmp/scratch-6sls                                                     | scratch/6sls5.6.1                                  | 867273c04 | 1     |
| /home/marlonsc/worktrees/ai-hub-converge                                            | fix/aihub-converge-adopt                           | 317957256 | 3     |
| /home/marlonsc/worktrees/ai-hub/deploy-verdict                                      | fix/deploy-integration-verdict-20261203            | 973d6b8af | 0     |
| /home/marlonsc/worktrees/ai-hub/flext-strict-tratar-erro                            | fix/flext-strict-tratar-erro-20261203              | 0ad1ec169 | 0     |
| /home/marlonsc/worktrees/ai-hub/sweep-retire                                        | fix/wip-sweep-retire-merged-20261203               | ee2c87847 | 0     |
| /home/marlonsc/worktrees/ai-hub/trinity-pin                                         | fix/trinity-pin-20261201                           | 86850c0d6 | 1     |
| /home/marlonsc/worktrees/ai-hub/upg-governance                                      | deps/agents-governance-lei8-20261203               | 53b6b932e | 0     |
| /home/marlonsc/worktrees/ai-hub/wip-autopilot                                       | feat/wip-autopilot-20261203                        | 0b53924c0 | 1     |
| /home/marlonsc/worktrees/ai-hub/wip-autopilot-plan                                  | docs/wip-autopilot-plan-20261203                   | d2235667e | 0     |

## Manifesto flext

| worktree                                                                             | branch                                               | HEAD       | dirty |
| ------------------------------------------------------------------------------------ | ---------------------------------------------------- | ---------- | ----- |
| /home/marlonsc/flext                                                                 | 0.12.0-dev                                           | 5c02a36ff0 | 32    |
| /home/marlonsc/.local/share/kilo/worktree-pool/flext-397f6368152a/cosmic-opportunity | HEAD                                                 | 7a3df131fb | 0     |
| /home/marlonsc/flext-rig-merge-repair-tip                                            | wip/rig-merge-repair-tip-20261129                    | a9789a53b9 | 11    |
| /home/marlonsc/flext-upg-fleet                                                       | wip/flext-upg-fleet                                  | 9b32938b9b | 56    |
| /home/marlonsc/flext-wip-5dbxq1                                                      | wip/flext-5dbxq.1-int                                | 93ee18a4e4 | 28    |
| /home/marlonsc/flext-wip-flext-06vym                                                 | fix/runner-repository-pytest-policy-20261118         | 3e7021c023 | 9     |
| /home/marlonsc/flext-wip-flext-0b20f                                                 | wip/flext-0b20f                                      | 9b5ef6f5e9 | 10    |
| /home/marlonsc/flext-wip-flext-0in0k.32                                              | wip/flext-0in0k.32                                   | ed3813d8ce | 11    |
| /home/marlonsc/flext-wip-flext-1qp8q                                                 | wip/flext-1qp8q                                      | 0641b49033 | 29    |
| /home/marlonsc/flext-wip-flext-2egd1                                                 | wip/flext-2egd1                                      | 765a1ca9b7 | 9     |
| /home/marlonsc/flext-wip-flext-2l5y1                                                 | wip/flext-2l5y1                                      | 82b642eec6 | 27    |
| /home/marlonsc/flext-wip-flext-3bpcb                                                 | wip/flext-3bpcb                                      | e361266135 | 18    |
| /home/marlonsc/flext-wip-flext-3gjbc                                                 | fix/flext-3gjbc-unified-admission-testmon            | 131abe6b3b | 9     |
| /home/marlonsc/flext-wip-flext-4iuvt                                                 | wip/flext-4iuvt                                      | 9b5ef6f5e9 | 9     |
| /home/marlonsc/flext-wip-flext-4wa0l                                                 | fix/flext-root-infra-tip-20261122                    | 9731fc067f | 10    |
| /home/marlonsc/flext-wip-flext-4wa0l.1                                               | fix/flext-4wa0l.1-gh-toolchain                       | 734e8c0b23 | 38    |
| /home/marlonsc/flext-wip-flext-512yn.6                                               | fix/flext-512yn.6-ci-no-check-full                   | 9b32938b9b | 29    |
| /home/marlonsc/flext-wip-flext-512yn.7                                               | wip/flext-512yn.7                                    | 8761c825d2 | 32    |
| /home/marlonsc/flext-wip-flext-512yn.8                                               | wip/flext-512yn.8-check-once                         | 117245e8e3 | 31    |
| /home/marlonsc/flext-wip-flext-5dbxq.1                                               | wip/flext-5dbxq.1                                    | 35d2e9d13f | 29    |
| /home/marlonsc/flext-wip-flext-6fekf                                                 | wip/flext-6fekf                                      | 08955e9b54 | 31    |
| /home/marlonsc/flext-wip-flext-6wm21                                                 | wip/flext-6wm21                                      | 734e8c0b23 | 38    |
| /home/marlonsc/flext-wip-flext-7pk9h                                                 | fix/flext-7pk9h-cleanup-outcome                      | 9b5ef6f5e9 | 40    |
| /home/marlonsc/flext-wip-flext-80ios                                                 | wip/flext-80ios                                      | 14f00868e2 | 34    |
| /home/marlonsc/flext-wip-flext-8bbu5                                                 | wip/flext-8bbu5                                      | 9b32938b9b | 28    |
| /home/marlonsc/flext-wip-flext-8hkfn                                                 | fix/flext-8hkfn-admission-light-forms                | 131abe6b3b | 9     |
| /home/marlonsc/flext-wip-flext-9ce9p                                                 | wip/flext-9ce9p                                      | 9b5ef6f5e9 | 9     |
| /home/marlonsc/flext-wip-flext-9l09v                                                 | wip/flext-9l09v                                      | 9b5ef6f5e9 | 9     |
| /home/marlonsc/flext-wip-flext-9yv8p                                                 | wip/flext-9yv8p                                      | 0641b49033 | 29    |
| /home/marlonsc/flext-wip-flext-am918                                                 | wip/flext-am918                                      | 9b5ef6f5e9 | 10    |
| /home/marlonsc/flext-wip-flext-b4gw3.6                                               | wip/flext-b4gw3.6                                    | 9b5ef6f5e9 | 9     |
| /home/marlonsc/flext-wip-flext-be6n4                                                 | fix/import-law-no-layer-zero-ban-20261119            | 9b5ef6f5e9 | 9     |
| /home/marlonsc/flext-wip-flext-bp023                                                 | wip/flext-bp023                                      | 7048a8e5be | 27    |
| /home/marlonsc/flext-wip-flext-brr3y.5                                               | wip/flext-brr3y.5                                    | c36f0e0d9c | 28    |
| /home/marlonsc/flext-wip-flext-cldup                                                 | wip/flext-cldup                                      | ed3813d8ce | 46    |
| /home/marlonsc/flext-wip-flext-cldup.1                                               | fix/standalone-fleet-requirements-20261117           | 3b4fec33c0 | 9     |
| /home/marlonsc/flext-wip-flext-e5neh                                                 | wip/flext-e5neh                                      | 73d14e7ee0 | 27    |
| /home/marlonsc/flext-wip-flext-ejwc0                                                 | wip/flext-ejwc0                                      | f4817b7162 | 10    |
| /home/marlonsc/flext-wip-flext-eowx6                                                 | wip/flext-eowx6                                      | 5c02a36ff0 | 29    |
| /home/marlonsc/flext-wip-flext-fadmr                                                 | wip/flext-fadmr                                      | 9b5ef6f5e9 | 10    |
| /home/marlonsc/flext-wip-flext-fadmr.1                                               | wip/flext-fadmr.1                                    | 9b5ef6f5e9 | 10    |
| /home/marlonsc/flext-wip-flext-fzxi0                                                 | wip/flext-fzxi0                                      | 9b32938b9b | 29    |
| /home/marlonsc/flext-wip-flext-glyyx                                                 | wip/flext-glyyx                                      | e432186d6a | 32    |
| /home/marlonsc/flext-wip-flext-gmpyc                                                 | fix/rope-field-metadata-test-budget-20261118         | b75ede65fa | 9     |
| /home/marlonsc/flext-wip-flext-grlt5                                                 | wip/flext-grlt5                                      | ed3813d8ce | 9     |
| /home/marlonsc/flext-wip-flext-itkcb                                                 | hotfix/flext-itkcb-tests-budget                      | eefa99f9c2 | 9     |
| /home/marlonsc/flext-wip-flext-jbn0h                                                 | wip/flext-jbn0h                                      | d719fc1c2c | 38    |
| /home/marlonsc/flext-wip-flext-jbn0h-tip                                             | fix/flext-jbn0h-scratch-create                       | a89608693c | 8     |
| /home/marlonsc/flext-wip-flext-jt48c                                                 | wip/flext-jt48c                                      | e9d39bee73 | 32    |
| /home/marlonsc/flext-wip-flext-juda0                                                 | integration/flext-tests-consolidated-20261122        | 734e8c0b23 | 38    |
| /home/marlonsc/flext-wip-flext-lu8cn                                                 | wip/flext-lu8cn                                      | 673c391251 | 31    |
| /home/marlonsc/flext-wip-flext-m2fo7                                                 | feat/tests-profile-opt-in-flext-m2fo7                | 131abe6b3b | 9     |
| /home/marlonsc/flext-wip-flext-m6igj                                                 | fix/flext-m6igj-rope-pin                             | 734e8c0b23 | 38    |
| /home/marlonsc/flext-wip-flext-mgto1                                                 | wip/flext-mgto1                                      | 0641b49033 | 29    |
| /home/marlonsc/flext-wip-flext-mkake                                                 | wip/flext-mkake                                      | 734e8c0b23 | 38    |
| /home/marlonsc/flext-wip-flext-o7ui2                                                 | perf/flext-o7ui2-tree-inventory                      | 6cb3662fe9 | 8     |
| /home/marlonsc/flext-wip-flext-ogvkt                                                 | wip/flext-ogvkt                                      | 9b5ef6f5e9 | 9     |
| /home/marlonsc/flext-wip-flext-orde2                                                 | wip/flext-orde2                                      | 9b5ef6f5e9 | 11    |
| /home/marlonsc/flext-wip-flext-ovm8s                                                 | wip/flext-ovm8s                                      | 9b32938b9b | 31    |
| /home/marlonsc/flext-wip-flext-pfume                                                 | wip/flext-pfume                                      | 9b5ef6f5e9 | 10    |
| /home/marlonsc/flext-wip-flext-qy8k3                                                 | wip/flext-qy8k3-runner                               | 9b5ef6f5e9 | 9     |
| /home/marlonsc/flext-wip-flext-r9vkd                                                 | wip/flext-r9vkd                                      | 812826af57 | 32    |
| /home/marlonsc/flext-wip-flext-rb4cl                                                 | wip/flext-rb4cl                                      | cad9577870 | 9     |
| /home/marlonsc/flext-wip-flext-s2ugf.3.13-reproject                                  | wip/flext-s2ugf.3.13-reproject                       | fcd6a5cca1 | 54    |
| /home/marlonsc/flext-wip-flext-t1d4u                                                 | wip/flext-t1d4u                                      | 9b5ef6f5e9 | 10    |
| /home/marlonsc/flext-wip-flext-t5irt                                                 | wip/flext-t5irt                                      | 0bcc40c899 | 30    |
| /home/marlonsc/flext-wip-flext-tpgrp                                                 | fix/rewire-own-package-deep-imports-20261119         | 0ddab2e547 | 9     |
| /home/marlonsc/flext-wip-flext-vujmd                                                 | wip/flext-vujmd                                      | e6fbec8c40 | 9     |
| /home/marlonsc/flext-wip-flext-w3un1                                                 | wip/flext-w3un1                                      | 9b32938b9b | 29    |
| /home/marlonsc/flext-wip-flext-wf46s                                                 | feat/cli-deferred-routes-20261119                    | 9b5ef6f5e9 | 9     |
| /home/marlonsc/flext-wip-flext-wggh0                                                 | wip/flext-wggh0                                      | d1b905c954 | 33    |
| /home/marlonsc/flext-wip-flext-wjzzi                                                 | wip/flext-wjzzi                                      | 197c592822 | 27    |
| /home/marlonsc/flext-wip-flext-x295i                                                 | wip/flext-x295i                                      | 339b697074 | 29    |
| /home/marlonsc/flext-wip-flext-xow5k                                                 | wip/flext-xow5k                                      | 1d6156605c | 16    |
| /home/marlonsc/flext-wip-flext-xps6d                                                 | perf/yaml-engine-once-flext-xps6d                    | 131abe6b3b | 9     |
| /home/marlonsc/flext-wip-flext-xuq3x                                                 | wip/flext-xuq3x                                      | d719fc1c2c | 38    |
| /home/marlonsc/flext-wip-guides-review                                               | wip/flext-guides-review-fixes                        | 4e38692570 | 27    |
| /home/marlonsc/flext-wip-pr778                                                       | pr-778                                               | f9768f9d4c | 175   |
| /home/marlonsc/flext-wip-review-docs                                                 | wip/review-docs-20261203                             | ad1a1b9f71 | 28    |
| /home/marlonsc/flext/.claude/worktrees/charming-liskov-943ca5                        | claude/charming-liskov-943ca5                        | fd3430fc83 | 154   |
| /home/marlonsc/flext/.claude/worktrees/kilo-code-flext-violations-89bd05             | docs/flext-lgbai-adr032-fixture-admission            | fd3430fc83 | 129   |
| /home/marlonsc/flext/.kilo/worktrees/ivy-mixture                                     | ivy-mixture                                          | 582c6daef7 | 124   |
| /home/marlonsc/flext/worktrees/adr-010-rope                                          | docs/adr-010-rope-source-authority                   | 9ddbcb032d | 64    |
| /home/marlonsc/flext/worktrees/adr038-d9                                             | docs/adr038-projection-checkout-independent-20261126 | 8eaf3866aa | 63    |
| /home/marlonsc/flext/worktrees/docs-setup-adr                                        | docs/setup-reproducible-runtime-20261126             | 6359e321bc | 65    |
| /home/marlonsc/flext/worktrees/ezljc-plan-final                                      | docs/flext-lyjty-member-runtime-refusal              | 131abe6b3b | 340   |
| /home/marlonsc/flext/worktrees/flext-3p8fq                                           | fix/flext-3p8fq-lazy-code-read-once                  | 57aa9a6948 | 20    |
| /home/marlonsc/flext/worktrees/flext-5dbxq.8-validation                              | HEAD                                                 | 764b13f735 | 31    |
| /home/marlonsc/flext/worktrees/flext-5dbxq.9                                         | HEAD                                                 | 764b13f735 | 30    |
| /home/marlonsc/flext/worktrees/flext-adr030-relock                                   | docs/adr030-release-relock                           | e7c4b9a5f7 | 28    |
| /home/marlonsc/flext/worktrees/flext-db22c                                           | codex/flext-db22c-parent                             | 0641b49033 | 28    |
| /home/marlonsc/flext/worktrees/flext-db22c-bounded-mod                               | codex/flext-db22c-bounded-mod                        | 0641b49033 | 29    |
| /home/marlonsc/flext/worktrees/flext-db22c-candidate                                 | codex/flext-db22c-parent-candidate                   | 0641b49033 | 28    |
| /home/marlonsc/flext/worktrees/flext-db22c-one-check                                 | codex/flext-db22c-one-check                          | 0641b49033 | 33    |
| /home/marlonsc/flext/worktrees/flext-ejwc0.1                                         | fix/flext-ejwc0.1-tests-namespace                    | 193bc9bb11 | 48    |
| /home/marlonsc/flext/worktrees/flext-f400x                                           | docs/flext-f400x-verb-adr-align                      | 4eb74ca8b6 | 61    |
| /home/marlonsc/flext/worktrees/flext-inceq-law                                       | docs/tests-full-records-testmon-no-deadline          | 56f0beb0cc | 52    |
| /home/marlonsc/flext/worktrees/flext-jskve.1                                         | codex/flext-jskve.1                                  | 0641b49033 | 28    |
| /home/marlonsc/flext/worktrees/flext-r5kes-docs                                      | wip/flext-r5kes-docs                                 | 8eda23b0d6 | 151   |
| /home/marlonsc/flext/worktrees/infra-converge-bump                                   | chore/bump-infra-converge-20261127                   | fc8fa461f5 | 93    |
| /home/marlonsc/flext/worktrees/lanes-20261125                                        | HEAD                                                 | 676bace3c7 | 29    |
| /home/marlonsc/flext/worktrees/pin-ldif                                              | chore/pin-flext-ldif-root-dse-20261126               | 7df1f7cd3d | 58    |
| /home/marlonsc/flext/worktrees/pr755                                                 | preserve/flext-rig-x-20261125                        | 69d1c2de7e | 37    |
| /home/marlonsc/flext/worktrees/pr762-review                                          | codex/flext-inceq-retire-orphaned-catalog            | 81829c7473 | 31    |
| /home/marlonsc/flext/worktrees/pr765-native-proof                                    | codex/flext-yhxo0-c4-metadata                        | 764b13f735 | 32    |
| /home/marlonsc/flext/worktrees/root-pin-20261203                                     | chore/pin-member-tips-20261203                       | 9f8312d0be | 28    |
| /home/marlonsc/flext/worktrees/root-x-adopt                                          | docs/make-commands-verify-lanes-retired-20261126     | 3e85f65d05 | 65    |
| /home/marlonsc/flext/worktrees/schema-validate-draft-20261121                        | fix/schema-validate-draft-20261121                   | 370e1d5c50 | 9     |
| /home/marlonsc/tmp/claude-1000/pr-wip-review-docs-20261203                           | adopt/wip-review-docs-20261203                       | 0aef0678aa | 28    |
| /home/marlonsc/worktrees/flext-lazy                                                  | HEAD                                                 | 7535346f65 | 8     |
| /home/marlonsc/worktrees/flext/bump-gitlinks-20261125                                | chore/bump-gitlinks-check-unico-20261125             | f9768f9d4c | 183   |
| /home/marlonsc/worktrees/flext/check-unico-20261125                                  | docs/check-unico-2791-20261125                       | e5dca9d954 | 14    |
| /home/marlonsc/worktrees/flext/lyjty-workspace-proof-20261122                        | docs/flext-drts0-qualified-make-fixture              | 97af453cba | 10    |
| /home/marlonsc/worktrees/gc-rig-maintenance-20261128/flext                           | HEAD                                                 | d6046e1fb1 | 32    |

## Manifesto agents

| worktree                                                       | branch                               | HEAD     | dirty |
| -------------------------------------------------------------- | ------------------------------------ | -------- | ----- |
| /home/marlonsc/agents                                          | rule/expected-error-handling         | 3b089b73 | 1     |
| /home/marlonsc/agents-dev-merge                                | HEAD                                 | f554a3e6 | 0     |
| /home/marlonsc/agents-fix-canon                                | fix/canonical-commands-host-vocab    | c3a243ea | 1     |
| /home/marlonsc/agents-wip-ag-2549                              | wip/ag-2549                          | 42033f7a | 0     |
| /home/marlonsc/agents-wip-ag-2rrm                              | docs/ag-2rrm-check-once              | 9530682b | 0     |
| /home/marlonsc/agents-wip-ag-2v9u                              | wip/ag-2v9u                          | 4ed56d06 | 0     |
| /home/marlonsc/agents-wip-ag-5imh.3.1                          | wip/ag-5imh.3.1                      | 271c1701 | 0     |
| /home/marlonsc/agents-wip-ag-5imh.3.2                          | wip/ag-5imh.3.2                      | 88b086f3 | 0     |
| /home/marlonsc/agents-wip-ag-5imh.3.3                          | wip/ag-5imh.3.3                      | 3245c5a6 | 0     |
| /home/marlonsc/agents-wip-ag-5imh.3.4                          | wip/ag-5imh.3.4                      | b3a847e0 | 0     |
| /home/marlonsc/agents-wip-ag-6fih                              | wip/ag-6fih                          | 1cf9a92b | 0     |
| /home/marlonsc/agents-wip-ag-7uaq                              | wip/ag-7uaq                          | d3784346 | 0     |
| /home/marlonsc/agents-wip-ag-hhbu                              | wip/ag-hhbu                          | 02ff5354 | 0     |
| /home/marlonsc/agents-wip-ag-s5x0                              | wip/ag-s5x0                          | 42033f7a | 0     |
| /home/marlonsc/agents-wip-ag-timf                              | wip/ag-timf                          | 756f84cc | 0     |
| /home/marlonsc/agents-wip-ag-tio5                              | wip/ag-tio5                          | 195148e3 | 0     |
| /home/marlonsc/agents-wip-expected-errors                      | fix/canonical-commands-owner-wording | ea7588cc | 0     |
| /home/marlonsc/agents-wip-fix-487-review                       | wip/fix-487-review                   | 3467ee8a | 2     |
| /home/marlonsc/agents-wip-independent-review                   | wip/independent-review               | 515c91b9 | 0     |
| /home/marlonsc/agents-wip-review-threads                       | fix/review-threads-463-470           | fd449f6f | 0     |
| /home/marlonsc/agents-wt-six-levels                            | rule/six-levels-20261207             | da010e48 | 0     |
| /home/marlonsc/agents/.claude/worktrees/enxuto                 | plan/governanca-enxuta               | f6c0d7f7 | 2     |
| /home/marlonsc/tmp/opencode/agents-rule                        | rule/logging-taxonomy                | 8e437e7d | 0     |
| /home/marlonsc/worktrees/agents/global-delivery-order-20261121 | docs/global-delivery-order-20261121  | 2974e779 | 1     |
| /home/marlonsc/worktrees/agents/lei8-tratar-erro               | fix/lei8-tratar-erro-20261203        | 00532a9f | 0     |
| /home/marlonsc/worktrees/gc-rig-maintenance-20261128/agents    | HEAD                                 | 0fd40a54 | 2     |
