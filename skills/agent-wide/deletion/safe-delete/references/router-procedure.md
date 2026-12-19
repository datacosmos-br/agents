# Procedimento do Safe Delete

## Safe Delete

Exclua apenas alvos exatos e possuídos, e exclua de forma efetiva: o alvo sai do
disco na mesma operação. O histórico do Git é o único meio de recuperação (decisão do
operador de 2026-12-19); não existe quarentena, lixeira, cópia de backup, irmão
`.bak`/`.bkp` nem período de espera. Esta skill também se aplica quando um cutover
aprovado substitui código rastreado: a substituição, a reconexão de consumidores e a
exclusão são uma única mudança atômica, nunca uma sequência de compatibilidade ou
rollback.

### Cutover atômico de fonte

1. Resolva o dono substituído, o dono substituto, cada produtor e consumidor, testes,
   fixtures, config, superfícies geradas, documentação e termo semântico.
2. Reconecte cada consumidor e exclua o caminho substituído no mesmo cutover
   (`rules/law.md` item 6). O Git mantém histórico, não autoridade de rollback: nada é
   arquivado, quarentenado, copiado ou lido em duplicidade.
3. Exclua testes e artefatos que existem apenas para o contrato antigo; reescreva testes
   para o comportamento sobrevivente.
4. Prove resíduo zero, comportamento público do runtime, propagação causal de falha e
   gates nativos antes que o cutover possa fazer landing.

### Aposentadoria de artefatos e dados

1. Resolva cada alvo literal e classifique-o como saída gerada declarada, dado
   transitório de propriedade da ferramenta, dado governado ou trabalho
   desconhecido/concorrente.
2. Inspecione referências, status do repositório, handles ou locks abertos, tipos de
   arquivo especiais e o dono canônico antes da mutação. Nunca infira propriedade pelo
   nome.
3. Trabalho desconhecido, concorrente, vivo ou de banco de dados não é alvo: fica fora
   da exclusão com dono e próximo passo registrados, e os demais alvos exatos seguem.
   Isso não é retenção nem espera; o alvo aprovado é excluído agora.
4. Remova saída gerada apenas através de sua primitiva de limpeza declarada. Uma saída
   diferente de zero, timeout, sinal ou limpeza incompleta propaga como a falha causal e
   deixa cada alvo posterior intocado.
5. Exclua o alvo aprovado diretamente: rastreado com `git rm` dentro de um commit;
   não rastreado com remoção exata do caminho literal. Se um alvo não rastreado
   precisa poder ser recuperado, commite-o antes de excluí-lo, para que entre no
   histórico; não há outro lugar de recuperação.
6. Verifique que o alvo está ausente do disco e da superfície ativa, o trabalho fora da
   exclusão permanece intacto, o diff do repositório está delimitado e os gates nativos
   estão verdes.

### Recuperação pelo histórico do Git

Quando algo excluído precisa voltar, confira e recupere pelo histórico, nunca por
cópia guardada:

1. Localize o último commit que contém o caminho: `git log --all --oneline -- <caminho>`
   (o commit da exclusão aparece primeiro; o conteúdo está no pai dele).
2. Confira o conteúdo antes de trazê-lo de volta: `git show <sha>^:<caminho>`.
3. Recupere escrevendo esse conteúdo no caminho e commitando a recuperação como mudança
   nova e atribuível (`git show <sha>^:<caminho> > <caminho>`), nunca com `git reset`,
   `git restore`, `git checkout --`, `git revert` ou `git stash`.

### Objetos grandes ou recursivos

Antes de excluir um alvo grande ou populado recursivamente, adquira sua propriedade
exclusiva declarada ou primitiva de serialização e inventarie cada objeto de nível
superior: raiz exata, tipo, dono canônico, estado no repositório e evidência de
processo/lock vivo. Um bloqueio numa entrada interna mantém fora da exclusão o objeto de
nível superior inteiro, sem exclusão parcial, e ele é reportado com o bloqueio exato; os
outros objetos seguem. Subárvores `.venv` são artefatos regeneráveis: exclua-as sem
percorrer, copiar ou arquivar o conteúdo. Exclua cada objeto aprovado diretamente; uma
interrupção deixa o fluxo como falho, com o que foi excluído e o que falta, e exige novo
preflight depois de corrigir a causa.

### Regras

- Nunca use exclusão ampla recursiva, variáveis ou globs não resolvidos, `git clean`,
  reset destrutivo, stash global ou exclusão forçada.
- Nunca crie quarentena, lixeira, diretório de retenção, cópia de backup ou irmão
  `.bak`/`.bkp`, nem adie a exclusão aprovada; o histórico do Git é a recuperação.
- Nunca prepare workspaces, repositórios, bancos de dados ou relatórios em `/tmp`.
- Nunca use a cautela de aposentadoria de artefatos para reter código rastreado
  substituído após um cutover aprovado; reconexão atômica e exclusão são a operação
  segura.
- Nunca repita uma exclusão com falha nem substitua outro comando; o conjunto parcial
  é reportado como falho, com o que foi concluído e o que falta, e a causa é corrigida
  antes de retomar. Nenhum alvo substituído sobrevive ao cutover aprovado; adiar a
  remoção é violação.
- Relate o que foi removido, o commit pelo qual pode ser recuperado (ou que não estava
  no histórico) e a evidência exata de validação.
