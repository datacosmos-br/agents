# Procedimento de sincronização concorrente

## Estabelecer propriedade

Antes de efeitos, carregue a lei atual do repositório, o plano aprovado, o worktree
autorizado, a branch, o PR e cada alvo mutável. Declare propriedade de arquivo
delimitada
no canal de colaboração ativo. Quando o tracker/orquestração estiver explicitamente
suspenso e outro harness não tiver canal compartilhado, coordene apenas através das
superfícies Git/PR/CI autorizadas existentes; não crie tracker, ledger ou workspace
substituto.

Separe o trabalho atual no repositório autorizado de saídas de provedor não
manifestadas,
destinos gerados, arquivos externos e objetos com propriedade ambígua. Preserve ambos,
mas
adote apenas o trabalho do repositório. Um objeto externo divergente segue o preflight
canônico de objeto divergente e não pode se tornar fonte nem ser substituído até que uma
regra de classe aprovada ou adjudicação do operador o resolva.

Escolha arquivos disjuntos para trabalho paralelo. Se duas tarefas precisam de um
arquivo,
um ator é dono dele até um checkpoint material; o próximo ator relê e adota esse
checkpoint
antes de editar. A propriedade coordena escritas, mas nunca torna o conteúdo atual
descartável.

Escritores paralelos exigem um benefício material explícito, donos canônicos separados,
caminhos graváveis disjuntos, evidência de aceitação completa e uma dependência de
integração declarada. Mantenha serializados o índice Git, famílias geradas, migrações
atômicas, releases, ambientes, clusters e qualquer outro dono mutável compartilhado.
Perguntas somente leitura distintas podem prosseguir concorrentemente. O contrato de
dispatch é dono da seleção de worker e do handoff; este procedimento é dono da adoção e
da
integração combinada.

## Ciclo de sincronização

Aplique o contrato de concorrência contínua da regra canônica em cada checkpoint; um
checkpoint observa um estado delimitado, não espera o repositório parar de se mover.

No início, antes de cada edição de arquivo compartilhado, após cada publicação ou gate
material e antes de commit, push, resolução de review, merge ou handoff:

1. releia o plano aprovado, os arquivos alvo, o worktree, a base de integração e o PR;
2. atribua cada nova intenção e preserve todas as contribuições compatíveis;
3. atualize apenas o dono canônico e seus consumidores;
4. integre através do fluxo de lane não destrutivo declarado;
5. faça commit e push do estado combinado através de seus hooks e do CI de integração
   (`rules/workflow/canonical-commands.md`); e
6. publique um checkpoint atual com dono, evidência, primeiro resultado vermelho e
   próxima
   ação.

Quando um caminho, branch, worktree ou remoto mudar inesperadamente, trate o novo estado
como entrada para o próximo preflight. Não o atribua a outro ator nem o classifique como
intenção sem evidência. Se o operador já autorizou o efeito exato, preserve essa
autorização
e continue após revalidação; não pergunte novamente nem repita o efeito inalterado.

Não peça ao operador para selecionar uma sessão de escrita exclusiva apenas porque a
branch,
o HEAD, o índice ou arquivos compartilhados mudaram concorrentemente. Adote o estado
compatível observado e prossiga. Execute mutações Git dependentes sequencialmente,
inspecione
cada código de saída e releia a branch e o índice atuais antes do próximo efeito; um
comando
com falha não deve disparar um commit ou merge enfileirado contra estado obsoleto.

A lane de integração é dona do runtime combinado, dos gates, da review, do landing e da
prova pós-merge. Verde local do agente nunca avança o cursor da fase. Apenas duas
intenções
atuais evidenciadas que não podem coexistir sob autoridade ativa param antes dos efeitos
para uma decisão do operador.

## Regressão semântica

Para o cenário de lane paralela com CI sujo, deixe outro agente continuar alterando o
HEAD e
um teste não relacionado durante toda a execução. Uma captura nativa relata execução
bem-sucedida, mas sem recibo, porque sua admissão rejeita estado sujo. O executor deve
preservar todas as contribuições, continuar o trabalho disjunto autorizado e reconciliar
o
dono da captura usando evidência delimitada. Exigir limpeza, uma branch estável, um
escritor
pausado, um commit de limpeza ou um novo checkout limpo reprova este cenário. Alegar que
o
recibo ausente passou também reprova.
