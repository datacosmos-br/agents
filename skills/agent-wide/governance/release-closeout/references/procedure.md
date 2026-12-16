# Procedimento de fechamento de release

## Preflight

Resolva o escopo do incremento, a branch de integração, o SHA mergeado, a superfície
pública do runtime, os gates nativos aplicáveis, os donos gerados, o estado de review e
landing, o modo do tracker e cada produtor e consumidor tocado antes de alterar o estado
de fechamento. Classifique fluxos de trabalho com token externo antes da invocação. Se
um token estiver ausente, registre o fluxo como `NOT EXECUTED`; ele não fornece
evidência verde, mas não bloqueia o contrato de fechamento restante. Essa exclusão nunca
se aplica a um alerta ou achado observado independentemente: todo item acionável
permanece aberto até que seu dono seja corrigido e a evidência autoritativa disponível
esteja limpa.

Evidência ausente, obsoleta, conflitante ou inacessível para no primeiro defeito causal.
Não execute um comando substituto, não infira um endpoint de tracker, não aceite um
aviso ou skip, não repita um gate que falhou nem estreite a alegação de fechamento.

Quando o runtime canônico do tracker estiver explicitamente suspenso, não crie banco de
dados, tracker ou ledger alternativo. Preserve evidência apenas em superfícies Git, PR,
review, check e CI autorizadas separadamente; o item do tracker permanece não resolvido
e o incremento não está concluído.

## Evidência exigida

Toda evidência deve descrever o mesmo SHA de integração mergeado:

1. os gates nativos aplicáveis de propriedade do repositório, com comando, diretório de
   trabalho, código de saída, saída decisiva e escopo coberto, mais cada fluxo com token
   externo excluído registrado como `NOT EXECUTED`;
2. uso material através da superfície pública do runtime entregue;
3. implantação ou reconciliação do runtime entregue a partir do mesmo SHA de integração
   mergeado quando o repositório é dono desse runtime;
4. review independente concluída e registro de mudança mergeado;
5. fechamento do tracker canônico quando seu runtime estiver disponível;
6. remoção do workspace da lane do incremento após o landing; uma lane já mergeada
   pode recusar `wip clean` ("no capture transactions"): só com declaração
   explícita do operador de concluída/obsoleta e depois de excluir os contextos
   protegidos (checkout primário/compartilhado, worktree travada, processo vivo,
   bead em andamento), aposente a worktree pelo dono. Antes disso: `git fetch` e
   prove que a branch está contida em `origin/<branch de integração>`; como uma
   ref Git aponta apenas para commits, capture o WIP não commitado primeiro,
   publique `refs/heads/preserve/<data>/<repo>-<worktree>-<sha8>` **no origin**
   (nunca apenas bundle local) e registre o SHA final no bead;
7. variação líquida de linhas para uma substituição, ou uma classificação explícita de
   capacidade aditiva quando nada foi substituído.

Registre cada critério de aceitação em seu bead: comando nativo, diretório de trabalho,
código de saída, saída decisiva e recibo, vinculados ao SHA exato revisado e mergeado.
Após o merge, repita a aceitação através do ponto de entrada público do runtime
publicado e registre os recibos de implantação e runtime no mesmo bead.

Não trate verde local ou apenas de branch, uma review aberta, um commit enviado ou um
artefato não mergeado como evidência de integração.

Não rotule a implementação como completa, entregue, resolvida ou pronta enquanto
qualquer CI, aprovação, merge, pós-merge, resíduo ou linha de tracker exigido estiver
aberto. Tal alegação dividida é fechamento parcial mesmo quando o relatório diz
separadamente que a fase permanece aberta.

## Auditoria de resíduo zero

Exija que cada linha esteja vazia:

- código morto e artefatos gerados obsoletos;
- shims de compatibilidade, aliases, wrappers, fallbacks ou leitores duplos;
- consumidores e testes ainda usando o contrato substituído;
- notas de limpeza adiadas, tarefas de exclusão de acompanhamento ou publicações
  parciais;
- alertas ou achados de segurança observados independentemente, mesmo quando um scanner
  separado protegido por token estiver `NOT EXECUTED`;
- workspace, review ou item de tracker do incremento abertos.

Inspecione estruturalmente onde disponível e revise cada correspondência. Um consumidor
remanescente válido, gate diferente de zero, publicação incompleta ou linha aberta
mantém todo o incremento ativo. Corrija cada linha acionável e repita sua prova
invalidada; nunca a carregue adiante como aviso, relatório de bloqueio ou tarefa da
próxima fase.

## Fechamento atômico

Publique o registro de fechamento e altere o estado canônico de fechamento apenas depois
que toda a evidência exigida e as verificações de resíduo zero forem bem-sucedidas. Se
qualquer escrita final ou operação de dono falhar, preserve sua cadeia causal bruta e
deixe o incremento aberto.

O registro de saída contém o SHA mergeado, a evidência exata, os resultados de resíduo
zero, a variação líquida de linhas, o estado de review e tracker, a remoção do workspace
e qualquer bloqueio. Nunca afirme conclusão de fase apenas a partir de commit, push,
review ou CI verde.
