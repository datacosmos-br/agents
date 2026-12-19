---
name: taxonomy-design
description: "Cria, avalia ou consolida uma taxonomia (eixos, categorias, contrato por categoria, teste de classificação) para qualquer conjunto de itens, como tags de catálogo, bases do Notion ou Jira. USE FOR: propor ou melhorar classificação sem aplicá-la."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0052] Desenho de taxonomia

Proponha ou melhore a classificação de um conjunto de itens. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Identifique conjunto, finalidade, público e o tipo de pedido (diagnóstico, proposta,
   melhoria ou aplicação); leia os itens e a taxonomia vigente, incluindo opções reais.
2. Escolha eixos independentes (assunto, área, finalidade, estado, relações) sem
   misturar maturidade com tipo; reutilize o que existe; sem categoria vazia.
3. Dê a cada categoria um contrato: propósito, inclusão e exclusão, exemplos, fronteira,
   valor único ou múltiplo, precedência e quando deixar sem classe.
4. Teste com casos positivos, negativos, de fronteira e de sobreposição; outra pessoa
   deve reproduzir o resultado. Título igual não prova duplicação.
5. Proposta não autoriza alterar categorias, registros ou esquema; fusão e exclusão
   exigem autorização do operador; filtro não é controle de acesso.
6. Lacunas e conflitos saem com o motivo; amostra é declarada como amostra, nunca como
   inventário.

Conjunto sem itens ou finalidade bloqueia: nomeie o defeito e peça o recorte.
