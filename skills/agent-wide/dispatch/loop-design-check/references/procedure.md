# Procedimento

## Desenhar

1. **Vale um loop?** Sim se a tarefa repete, a verificação é automatizável, o custo cabe e
   o agente tem ferramenta que executa e vê o resultado. Falhou uma: não crie o loop. Um
   repositório sem base de conferência, testes e lint só amplifica seus erros.
2. **Meta decidível.** Reescreva o objetivo até alguém sem o domínio rodar um comando e
   dizer se acabou. "Deixar bom" não decide; "suíte verde, nenhum teste removido ou
   enfraquecido, cobertura não reduzida e lista de mudanças gerada" decide. Ancore o
   pronto em fato externo (amostra de referência, total de origem, diferença contra a
   versão anterior) antes de asserção própria, que o agente pode afrouxar.
3. **Tipo.** Há teste de pronto: o loop termina ao atingi-lo. Sem fim, mantém um estado e
   só age sobre mudança, com banda morta para ruído. Com condição de saída (vigiar um PR
   até a CI passar), termina nela. Execução em horário certo é agendamento por fora.
4. **Esqueleto.** Manutenção: o loop lê um documento de estado em intervalo e age só se
   ele mudou; a coluna de pedido é só do humano, a de resultado só do loop, o estado
   avança sem voltar e o exit code do script é final. Construção do zero: planejar
   (especificação e aceite decidível), construir (sem tocar o aceite) e julgar (execução
   independente do aceite; passa, para; falha, devolve a razão a quem constrói).
5. **Freio.** Limite de tentativas, parada dura e escalada. Sem amortecimento, a
   realimentação oscila e queima tokens em silêncio.
6. **Implantação em três passos.** Rode uma vez à mão, o que obriga a dizer como o juiz
   decide; endureça em skill ou subagentes; só então agende.

## Revisar

Passe o loop por cada linha; um acerto manda o loop de volta.

| Falha                                                    | Pergunta                                       | Antídoto                                   |
| -------------------------------------------------------- | ---------------------------------------------- | ------------------------------------------ |
| Meta é platitude certa: gira e gasta                     | O critério de saída decide por máquina?        | Critério decidível por comando             |
| Verificação por aparência: diz "ok" e para               | O juiz é o réu? Regra determinística?          | Conferência, exit code e juiz independente |
| Só "testes passam": o agente apaga os testes             | Há fronteira do que não fazer, além do pronto? | Pronto mais fronteira juntos               |
| Conta com perguntar no meio: segue com a resposta errada | Existe esclarecimento só em execução?          | Esclarecer tudo antes de lançar            |
| Instruções e memória velhas: erra mais rápido            | Os documentos de que depende estão atuais?     | Dono nomeado e revisão periódica           |

## Limites de autoridade

- Aceite do trabalho é por gates externos e revisão independente (lei 10), não pela
  palavra do loop; um loop não aprova o que ele mesmo construiu.
- Efeito irreversível ou fora da autorização do operador (publicar, mesclar o que não foi
  autorizado, mover dinheiro) não é delegado a um loop automático.
- Um loop que reescreve as próprias regras exige revisão mais estrita antes de agir, não
  mais frouxa: o freio fica antes da ação, não como remendo depois.

## Fecho

Relate a meta decidível, a fronteira, o tipo, o juiz, o limite de tentativas e quais das
cinco falhas foram verificadas. Um loop em execução que já gira ou deriva segue para
`$agent-debug`; a iteração de entrega delimitada é o `ralph-loop`.
