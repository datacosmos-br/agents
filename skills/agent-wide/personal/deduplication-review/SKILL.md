---
name: deduplication-review
description: "Identifica repetições e sobreposições no conteúdo, propõe a consolidação preservando detalhes únicos e sinaliza duplicatas duvidosas. USE FOR: limpar documento, requisitos ou notas com informação repetida."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-14","usage:on-demand"]'
---

# [S0025] Revisão de duplicações

Limpe informação repetida sem encurtar o que é único. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Identifique repetições exatas, ideias repetidas com outras palavras, sobreposições,
   fatos, requisitos, tarefas e instruções duplicadas e seções consolidáveis.
2. Preserve detalhes únicos mesmo quando parecidos com outros.
3. Em duplicatas, mantenha a versão mais clara e completa; combine o que preserva
   contexto útil.
4. Nunca remova informação só por ser relacionada a outro ponto, nem mude o sentido.
5. Na dúvida, sinalize em vez de remover.
6. Entregue quatro partes: Duplicatas encontradas (com o motivo), Consolidação
   recomendada, Informação única e Versão limpa.

Material vazio ou escopo ambíguo bloqueia: nomeie o defeito e peça o recorte.
