# Procedimento do Safe Delete

## Safe Delete

Exclua apenas alvos exatos e possuídos com um contrato de recuperação explícito. Esta
skill também se aplica quando um cutover aprovado substitui código rastreado: a
substituição, a reconexão de consumidores e a exclusão são uma única mudança atômica,
nunca uma sequência de compatibilidade ou rollback.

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
   arquivo especiais e o dono canônico antes da mutação.
3. Preservar é estado temporário, nunca fecho: conteúdo desconhecido, sujo, bloqueado,
   vivo, de banco de dados, symlink ou especial é classificado, tem dono resolvido e
   próximo passo registrado; fica preservado só enquanto o bloqueio for real, e os demais
   alvos exatos seguem. Nunca infira propriedade pelo nome.
4. Remova saída gerada apenas através de sua primitiva de limpeza declarada. Uma saída
   diferente de zero, timeout, sinal ou limpeza incompleta propaga como a falha causal e
   deixa cada alvo posterior intocado.
5. Para material não rastreado aprovado que exige recuperação, mova o alvo exato
   atomicamente para a quarentena ou lixeira declarada no mesmo sistema de arquivos do
   repositório. Se nenhuma existir, crie a quarentena declarada; se o destino exigir
   autorização que só o operador dá, peça-a uma vez com o comando exato e continue os
   alvos que não dependem dela.
6. Verifique que o alvo pretendido está ausente da superfície ativa, os itens
   preservados permanecem intactos, o diff do repositório está delimitado e os gates
   nativos estão verdes.

### Adjudicação de objetos massivos e quarentena

Antes de qualquer efeito em um alvo grande ou populado recursivamente, adquira sua
propriedade exclusiva declarada ou primitiva de serialização e escreva um manifest
físico no sistema de arquivos de destino aprovado. Registre a identidade exata da raiz,
caminho relativo, tipo de arquivo, modo, propriedade, tamanho, timestamps, alvo literal
de symlink, classificação de dono canônico, estado do repositório e evidência de
processo/lock vivo para cada entrada incluída. Registre subárvores `.venv` como
artefatos regeneráveis excluídos sem percorrer, copiar, arquivar ou colocar seu conteúdo
em quarentena. Um bloqueio numa entrada interna retém o objeto de nível superior inteiro, sem
objeto parcial: ele é reportado com o bloqueio exato e registrado como retido no
manifest; os outros objetos de nível superior seguem.

A quarentena aprovada deve ser um diretório físico no mesmo sistema de arquivos com modo
`0700`; nenhum componente de caminho, manifest ou destino pode ser um symlink. Crie e
valide o manifest completo antes da mutação. Isole cada objeto de nível superior
aprovado do namespace ativo por rename atômico exato antes de recuperar qualquer entrada
interna. Esse rename é o ponto de commit da publicação. Apenas dentro da quarentena
isolada a recuperação pode desvincular um symlink exato registrado sem desreferenciar
seu alvo literal. Uma série de remoções de link é limpeza, nunca um lote atômico. A
interrupção preserva a quarentena respaldada por manifest, deixa o fluxo de trabalho
como falho e exige um novo preflight após corrigir a causa. Verifique que a fonte ativa
está ausente, a quarentena física e o manifest estão completos e cada objeto preservado
ou excluído permanece intocado.

### Regras

- Nunca use exclusão ampla recursiva, variáveis ou globs não resolvidos, `git clean`,
  reset destrutivo, stash global ou exclusão forçada.
- Nunca prepare backups, workspaces, repositórios, bancos de dados ou relatórios em
  `/tmp`.
- Nunca crie irmãos `.bak`/`.bkp` que deixem implementações antigas e novas ativas.
- Nunca use symlink, árvore projetada, ambiente virtual ou cópia entre sistemas de
  arquivos como quarentena.
- Nunca use a cautela de aposentadoria de artefatos para reter código rastreado
  substituído após um cutover aprovado; reconexão atômica e exclusão são a operação
  segura.
- Nunca repita uma exclusão com falha nem substitua outro comando; o conjunto parcial
  é reportado como falho, com o que foi concluído e o que falta, e a causa é corrigida
  antes de retomar. Nenhum alvo substituído sobrevive ao cutover aprovado; adiar a
  remoção é violação.
- Relate o que foi movido ou removido, seu local de recuperação ou irreversibilidade, e
  a evidência exata de validação.
