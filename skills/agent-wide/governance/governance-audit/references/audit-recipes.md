# Receitas de auditoria de governança

Estas receitas classificam a evidência de governança fornecida sem mutar seu dono.

## Preflight de runtime

Determine o tracker declarado, a autoridade de documentação, o dono da projeção e o
estado do runtime antes da inspeção. Quando o tracker estiver suspenso ou indisponível,
use apenas snapshots estáticos fornecidos e arquivos do repositório. Não invoque um
tracker, não selecione um endpoint nem substitua por outro banco de dados.

Após a restauração explícita do runtime, leia a ajuda canônica vigente antes de
selecionar qualquer comando somente leitura. Flags, endpoints e exemplos de comando
históricos não são autoridade reutilizável. Uma superfície de inspeção ausente é o
primeiro bloqueio.

## Verificações de estado do tracker

- conflitos de status: trabalho marcado em andamento enquanto uma dependência aberta o
  bloqueia;
- bloqueios obsoletos: trabalho bloqueado cujo bloqueador declarado não está mais
  aberto;
- trabalho em andamento sem dono ou sem worker;
- epics abertos sem descrição material;
- concentração de claims e inflação de prioridade;
- epics sobrepostos e candidatos a drain.

Timestamps sozinhos não provam obsolescência. Inspecione conteúdo, dependências
declaradas, propriedade viva e evidência atual do runtime.

## Verificações de conteúdo e projeção

- resolva cada arquivo citado e identificador de tracker através de seu dono canônico;
- identifique ancestrais fechados ainda apresentados como contexto vivo;
- compare os bytes da fonte canônica com as projeções físicas declaradas;
- trate caminhos graváveis duplos ou divergência entre fonte e projeção como
  bloqueantes;
- preserve as projeções durante a auditoria e recomende correção no dono da fonte.

## Verificações de corpus externo e histórico

- inspecione os routers relevantes e cada script, asset, manifest, marcador gerado,
  proveniência, licença e consumidor atual referenciado;
- derive resultado, gatilho, não gatilho, entradas, efeitos, contrato de falha, escopo e
  prova independentemente do nome de arquivo ou tipo histórico;
- compare essas semânticas com as regras, skills, comandos, runtime tipado e adaptadores
  de provedor atuais;
- classifique cada comportamento como já possuído, extensão de dono, capacidade distinta
  exigida ou resíduo rejeitado;
- rejeite projeções copiadas, updaters/runtimes estrangeiros, caminhos privados,
  aliases, fallback, retry, falha normalizada e comportamento sem consumidor atual.

O corpus fornecido permanece inalterado. Um recurso ilegível, licença ausente para
conteúdo que seria copiado, efeito executável que não pode ser atribuído ou dono atual
não resolvido é um P1 e para essa unidade. A síntese original de comportamento geral
pode continuar apenas quando sua evidência e propriedade estiverem completas.

## Severidade e relatório

- **P0**: orquestradores mutantes duplos, trabalho em voo sem dono ou duas verdades
  graváveis;
- **P1**: bloqueios obsoletos, contrato de epic ausente, concentração de claims,
  trabalho zumbi ou podridão de link canônico;
- **P2**: inflação de prioridade, arqueologia de notas, referências mortas ou deriva de
  prosa não autoritativa.

Relatório: verificação | achado | evidência | ação correta do dono | severidade. A evidência
deve identificar sua fonte ou comando somente leitura e o resultado decisivo. Pare no
primeiro defeito causal de inspeção; não agregue verificações posteriores depois que ele
falhar.
