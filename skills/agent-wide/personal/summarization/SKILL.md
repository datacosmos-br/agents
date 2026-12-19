---
name: summarization
description: "Comprime material fornecido em resumos limitados sem mudar fatos, atribuição ou incerteza. USE FOR: pedirem resumo, síntese ou versão curta de um texto."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
  version: 3.0.0
---

# [S0050] Sumarização

Comprima material fornecido sem mudar fatos, atribuição, incerteza ou contexto de
decisão. Selecione a estrutura específica de audiência em
[modelos de resumo](references/approach-templates.md).

## Contrato

1. Estabeleça audiência, propósito, conjunto de fontes e comprimento pedido.
2. Lidere com a decisão, resultado ou conclusão que o leitor precisa.
3. Preserve números decisivos, unidades, datas, donos, interfaces, limitações,
   discordâncias e perguntas abertas.
4. Distinga declarações de fonte, inferência, correlação e causalidade.
5. Remova repetição e detalhe de apoio que não muda entendimento ou ação; nunca invente
   conteúdo faltante.
6. Para múltiplas fontes, reconcilie concordância e conflito com atribuição em vez de
   achatá-los num consenso falso.

Material-fonte obrigatório ausente, inacessível, vazio ou conflitante bloqueia um resumo
factual antes da escrita começar. Nomeie o primeiro defeito causal e não produza resumo
parcial, substituto inferido, template genérico ou fonte alternativa.
