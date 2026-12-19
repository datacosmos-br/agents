# Procedimento

1. Registre a versão e a fonte da spec; leia inteira antes de decompor.
2. Liste os requisitos e dê a cada um um identificador citável.
3. Derive tarefas distintas como fatias verticais: cada uma corta um caminho estreito e
   completo por todas as camadas que o requisito toca, não uma camada inteira isolada.
   Cada fatia cabe numa sessão de contexto novo e é verificável sozinha, com o requisito
   de origem e o aceite que a spec der (ausente fica `[TODO]`); requisito sem tarefa e
   tarefa sem requisito são lacunas a sinalizar. Prefatoração necessária vira a primeira
   tarefa.
4. Exceção, refatoração ampla: uma mudança mecânica cujo raio de impacto atravessa o
   código todo e não fecha verde em fatia vertical segue expandir, migrar em lotes por
   raio de impacto e contrair; cada lote é uma tarefa bloqueada pela expansão, e a
   contração é bloqueada por todos os lotes.
5. Dê a cada tarefa suas arestas de bloqueio: as tarefas que precisam terminar antes. Só
   depende de quem de fato a bloqueia; sem bloqueio, pode começar já e anda em paralelo.
6. Mapeie a bead: epic pai (a spec), uma bead por tarefa, arestas de dependência; deixe
   aceite, responsável e prazo ausentes como `[TODO]`.
7. Anote riscos, pontos abertos e tarefas que exigem design ou decisão. Evite caminhos
   de arquivo e trechos de código na descrição, que envelhecem; mantenha o comportamento
   de ponta a ponta que a tarefa entrega.
8. Entregue o mapa como proposta: por tarefa, título, bloqueada por, o que entrega e o
   aceite. A criação das beads é passo à parte, por `ai-hub wip open`, mediante ordem do
   operador.
