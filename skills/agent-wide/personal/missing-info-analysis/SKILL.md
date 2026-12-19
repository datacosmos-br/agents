---
name: missing-info-analysis
description: "Aponta informações ausentes, ambiguidades e perguntas sem resposta no material fornecido, priorizando o que bloqueia decisões e sem inventar respostas. USE FOR: analisar notas, requisitos, planos ou conversas antes de decidir ou executar."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-14","usage:on-demand"]'
---

# [S0038] Análise de lacunas

Encontre o que falta no material fornecido sem inventar o que não está lá. O método está
em [procedimento](references/procedure.md).

## Contrato

1. Analise só o material fornecido: notas, requisitos, planos, documentos, ideias,
   conversas ou detalhes de projeto.
2. Aponte perguntas sem resposta, requisitos, datas, donos, metas, contexto, recursos,
   decisões e próximos passos ausentes, além de afirmações ambíguas.
3. Distinga o que falta de verdade do que é irrelevante ou inferível do próprio
   material.
4. Para cada lacuna importante, diga por que ela importa e transforme-a em pergunta
   respondível.
5. Priorize o que bloqueia progresso, confunde ou muda uma decisão.
6. Se nada relevante faltar, diga isso em uma linha.

Material vazio bloqueia: nomeie o defeito e peça o conteúdo.
