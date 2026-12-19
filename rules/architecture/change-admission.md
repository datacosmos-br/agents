---
description: Uma mudança arquitetural, e qualquer afirmação sobre o que uma regra, um resultado de check ou uma configuração de check é, carrega prova completa antes de ser proposta ou usada
capsule_summary: |
  Toda declaração do operador é regra global. Agentes a persistem com seu escopo.
  Só o operador escreve regras. Propostas de agente exigem decisão do operador.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-14","route:both"]'
---

# [R0001] Admissão de mudança

Persista cada declaração do operador sob a [lei](../law.md), preservando seu escopo
completo. O mecanismo que o operador nomeia é o dono da mudança: nunca o substitua por
outro desenho, por um caminho que o agente prefere ou por uma regra nova. Só o operador
escreve regras. Proposta ou relatório de um agente não tem
autoridade para mudá-las. Quando o trabalho parecer precisar que uma regra exista ou
mude, essa parte para: a regra atual é citada com `file:line`, o texto proposto exato é
levado ao operador, uma regra por pergunta, e nenhum código, commit, pull request, merge
ou brief delegado a assume antes do sim explícito. Um texto de regra que chegou a uma
branch sem isso é levado ao operador de imediato. Todo brief a um agente delegado
carrega esta proibição.

A propagação de uma regra ajustada em todas as fontes é da [lei 6](../law.md), aplicada
pela ordem `operator-order-2026-12-18-general-execution-alignment`; cópia antiga é
mudança incompleta.

Toda alteração de regra ou texto de governança é anunciada como `de X para Y`, com
divergências confirmadas e sugestão de aplicação global; sem confirmação, nada muda. A
pergunta para só o ponto bloqueado; o resto continua no mesmo ciclo.

Uma mudança arquitetural, e qualquer alegação sobre a arquitetura, é admitida só com
tudo isto escrito onde é proposta, em cada sessão, agente, plano, projeto e discussão
([lei](../law.md) 1, `operator-order-2026-11-14-architecture-change-admission`):

1. o registro de decisão, guia e tracker que governam lidos, e o histórico do código em
   mudança buscado por decisão anterior no mesmo ponto;
2. o mecanismo declarado a partir da fonte, cada alegação com `file:line` ou uma sonda
   executada;
3. comportamento medido nas versões declaradas de toda ferramenta que checa o código
   (verificadores de tipo, linters, a biblioteca de modelos), com o que nenhuma
   ferramenta vê dito claramente;
4. toda opção, com o motivo de cada rejeitada falhar;
5. uma revisão independente que tenta falsificar a recomendação com sondas;
6. a população afetada contada inteira, nunca amostrada;
7. o registro de decisão emendado e aprovado pelo operador antes de qualquer código;
8. os testes que devem existir antes do pouso, por nome;
9. prova no ponto de entrada real de um consumidor real.

## Protocolo de aprendizado do operador

Toda correção ou declaração do operador é persistida como regra global no mesmo ciclo,
nunca descartada em silêncio:

1. reformule a correção como a mudança exata "de X para Y", citando o artefato e a
   seção;
2. revalide contra os registros existentes e declare cada divergência antes de escrever;
3. aplique no dono único e regenere as projeções gerenciadas (cápsula de governança,
   skills, docs/ADR), registrando no tracker e na memória no mesmo passo;
4. confirme ao operador o que mudou (de → para) e o que segue divergente;
5. escale com o bloqueio exato o que não puder aplicar.

A generalização é o padrão; um recorte só existe por ordem explícita do operador. A
resposta do operador é a última instância de desempate. O que foi aprendido acompanha a
fonte que o prova, sem duplicar o texto de outro artefato.

Uma afirmação usada como verdade precisa da mesma prova. O que uma regra diz é citado do
seu dono casado com a branch com `file:line`, nunca da memória, de um resumo ou do
relatório de outro agente; dois textos que discordam são ambos citados e a ordem de
autoridade decide. O que um check reporta carrega seu comando, diretório, versão da
ferramenta, configuração selecionada, exit e receipt, e nunca é estendido além do
repositório, fase e gates que rodaram. O que uma configuração de check é ou deveria ser
é lido da sua fonte da verdade e da projeção renderizada, ambos citados; mudá-la precisa
desta admissão e da decisão do operador sobre aquela chave.

Uma afirmação sem esta prova é rotulada não verificada onde é feita e não justifica
edição, merge, fechamento ou mudança de regra. Afrouxar uma regra que falha, pular uma
entrada, adicionar fallback, alargar um tipo só para silenciar um check, ou pousar
trabalho inacabado numa branch de integração é contorno ([lei](../law.md) 6, 8, 9, 10).
A revisão rejeita isso de qualquer autor; só a decisão do operador sobre aquele ponto
admite um.

