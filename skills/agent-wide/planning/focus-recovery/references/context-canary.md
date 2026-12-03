# Canário de contexto

Um sinal minúsculo repetido que revela cedo drift de instrução, perda por compactação ou
podridão de contexto — antes que uma restrição real seja violada em silêncio.

## Instalação

Declare o contrato da tarefa uma vez, depois faça desta a primeira linha de toda resposta:

```text
**<nome> · t<N> · ctx ok|ctx aging|ctx thin**
```

- Use o nome do operador (pergunte se desconhecido). Incremente `t<N>` a cada resposta.
- `ctx ok`: tarefa ancorada. `ctx aging`: sessão longa, recheque fatos. `ctx thin`:
  reconstruindo de resumos/memória parcial.
- Inseguro da contagem → emita `t?` e declare o canário disparado.

## Protocolo de disparo

Um disparo = linha faltante/malformada, contador resetado/pulado/repetido, ou perda
autodeclarada do contrato.

- **Qualquer falta, descontinuidade de contador ou perda declarada:**
  1. Pare de confiar no estado de chat propenso a drift.
  2. Valide o dono do checkpoint e o conteúdo completo. Quando o tracker canônico
     selecionado estiver disponível, publique um checkpoint durável atomicamente (objetivo,
     decisões, arquivos, evidência verificada, próximo passo). Enquanto estiver
     explicitamente suspenso, não publique tracker ou ledger substituto e reancore no plano
     aprovado, arquivos canônicos e evidência Git/PR/CI autorizada.
  3. Releia as instruções do projeto + o checkpoint antes de continuar.
  4. Revalide fatos recentes contra arquivos canônicos e a superfície de tracker declarada
     antes de agir sobre eles.

## Regras críticas

- O canário nunca substitui evidência — ele pede reancoragem, não adivinhação.
- Identidade, contador, dono do checkpoint ou evidência faltando bloqueiam trabalho
  posterior; pergunte ao operador em vez de fabricar estado ou continuar com memória
  parcial.
