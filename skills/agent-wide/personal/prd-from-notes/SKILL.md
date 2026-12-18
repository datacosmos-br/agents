---
name: prd-from-notes
description: "Converte notas brutas em PRD com Problema, Objetivos, Fora do escopo, Requisitos, Questões em aberto e Métricas de sucesso, ligando cada requisito à nota de origem. USE FOR: transformar notas, ideias, handoffs ou conversas em requisitos antes de decompor em trabalho."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0043] PRD a partir de notas

Estruture notas em requisitos sem inventar nenhum. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Use as seções Problema, Objetivos, Fora do escopo, Requisitos, Questões em aberto e
   Métricas de sucesso; sem seção vazia forçada.
2. Cada requisito aponta a nota ou fonte e se classifica em indispensável ou desejável;
   não invente requisito.
3. Suposição não é decisão: marque suposições e questões; critério indefinido fica
   pendente.
4. Aponte lacunas e conflitos entre notas; conflito de fontes vai para
   `inconsistency-detection`, lacuna para `missing-info-analysis`.
5. O PRD não cria beads nem aprova escopo; decomponha em trabalho com `spec-breakdown`.
6. Entregue onde o operador pediu, sem cópia paralela das notas.

Notas vazias ou sem problema identificável bloqueiam: nomeie o defeito e peça o material.
