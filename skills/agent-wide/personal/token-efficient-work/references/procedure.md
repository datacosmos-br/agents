# Procedimento

## Regras

1. **Localize antes de ler.** Não abra arquivo na esperança de achar algo. Busque o
   símbolo ou o texto, ou consulte o grafo (`$crg`), e leia a faixa em volta. Leia o
   arquivo inteiro só ao editar uma seção cuja lógica vizinha você ainda não viu.
2. **Sem releitura de confirmação.** Se a ferramenta de edição reportou sucesso, a mudança
   foi aplicada. Releia só se um formatador ou gerador declarado reescreve aquele arquivo,
   ou se precisa de contexto vizinho que ainda não viu.
3. **Reuse o estabelecido.** Um arquivo lido, um comando rodado ou um valor conferido neste
   turno vale até algo específico indicar mudança: tempo passado numa tarefa longa, outra
   lane ou processo tocando o mesmo arquivo, edição sua que o invalida. Estado
   compartilhado (git, tracker, WIP de outro ator, lei 11) e o início de uma retomada são
   conferidos de novo antes de escrever.
4. **Verificação proporcional ao risco.** Antes de adicionar uma checagem, nomeie o risco
   concreto que ela descarta; "não custa conferir" não é um risco. Um ajuste de prosa não
   pede teste; uma mudança num ponto compartilhado pede o teste mais estreito que cobre
   o próprio ponto e cada consumidor afetado (`$verification-loop`). A prova que
   sustenta "pronto" (entrada real, gates do hook e da CI) nunca é cortada, e o gate
   completo não se repete como prova (`rules/workflow/make-check-uma-vez.md`).
5. **Saída no tamanho da pergunta.** Pergunta de fato recebe uma frase. Não reafirme o
   pedido, não narre o plano passo a passo, não feche com resumo que repete o diff. Dê o
   resultado e o próximo passo; o estilo de saída ao operador é `$caveman`.

## Sinais de desperdício

- "Vou só conferir se aplicou" logo após um sucesso da ferramenta.
- Abrir um arquivo sem linha ou seção em mente.
- Repetir um comando de poucos turnos atrás sem motivo para o resultado mudar.
- Rodar build, lint ou teste que a tarefa não pede, para se sentir seguro.
- Colar log inteiro quando o trecho decisivo basta (`$agent-debug` se a pressão já degrada
  o raciocínio; `$focus-recovery` se ameaça o plano).

## Quando a regra não vale

Mudança de runtime vivo, alegação de ausência e integração exigem a prova completa da
lei 9 e da lei 10; economizar nelas é falha, não eficiência.
