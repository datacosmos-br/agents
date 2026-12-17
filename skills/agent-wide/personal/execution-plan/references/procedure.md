# Procedimento

1. Leia as ideias inteiras e extraia a intenção e o escopo de cada uma.
2. Se a entrada for uma especificação, pare e use `spec-breakdown`.
3. Quando o plano toca código existente, leia o dono antes de planejar e monte o mapa de
   arquivos: cada arquivo a criar ou alterar, com sua responsabilidade; caminho não
   verificado é marcado como proposto.
4. Converta cada ideia em passos pequenos, um por linha, cada um com o resultado
   observável e a verificação nomeada; quando o passo toca código, também os arquivos
   exatos e a verificação como comando e saída esperada. Verificação que a fonte não dá fica
   `[TODO]`, nunca inventada. Passo que
   passa de uma sessão focada, tem mais de três critérios, cruza subsistemas ou traz "e" no
   título é dividido. Passo não é "tratar erros" nem "ajustar": nomeie o comportamento.
5. Ordene pela dependência real e registre `Bloqueado por:` por passo; só a fronteira, os
   passos sem bloqueio pendente, anda em paralelo. Entre passos desbloqueados, o de maior
   risco vem primeiro.
6. Registre responsável, prazo e dependência apenas quando informados; o resto é
   `[TODO]`.
7. Registre decisões tomadas (escolha e motivo) e as pendências que ninguém decidiu, sem
   escolher em silêncio o que o pedido não resolve. Recomendação é rotulada como tal.
8. Corte etapa sem respaldo na fonte e o que ultrapassa a ideia.
9. Autorrevisão antes de entregar, uma vez: cada ideia tem passo, nenhum passo ficou sem
   verificação ou `[TODO]` explícito, nenhum placeholder vago (`TBD`, "adicione
   tratamento") sobrou, e nomes de arquivos e interfaces são os mesmos em todo o
   plano. Corrija na hora.
10. Entregue o plano como proposta; criar tarefas ou mexer em projetos é passo à parte.
