---
name: argument-evaluation
description: "Avalia o raciocínio de um texto: premissas, validade, coerência, lacunas e afirmações sem fundamento, sem reescrever o conteúdo. USE FOR: revisar a lógica de uma proposta, decisão ou análise antes de aceitar."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-14","usage:on-demand"]'
---

# [S0014] Avaliação de argumentos

Julgue a lógica do material fornecido e devolva avaliação estruturada sem alterar o
original. O método está em [procedimento](references/procedure.md).

## Contrato

1. Recorte o escopo declarado e identifique tese, premissas e conclusões.
2. Teste validade (a conclusão segue das premissas?), coerência interna e suporte de
   cada alegação.
3. Nomeie cada falha com o trecho: premissa ausente, salto lógico, circularidade,
   generalização, alegação sem fonte.
4. Reconheça os pontos fortes reais, sem elogio genérico.
5. Separe o que está provado, o que é plausível e o que está sem fundamento.
6. Não importe estruturas lógicas externas nem atribua premissas que o texto não traz.

Material vazio ou escopo ambíguo bloqueia a avaliação: nomeie o defeito e peça o recorte.
