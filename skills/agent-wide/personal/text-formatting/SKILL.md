---
name: text-formatting
description: "Melhora só a formatação do texto: títulos, blocos, quebras e ênfase, preservando palavras e conteúdo. USE FOR: deixar um texto mais legível antes de publicar. DO NOT USE FOR: corrigir ortografia ou gramática (use text-review) nem reescrever ou simplificar o conteúdo (use content-simplification)."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-14","usage:on-demand"]'
---

# Formatação de texto

Deixe o texto legível sem tocá-lo por dentro. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Só formatação: não troque palavras, não corrija erros, não reescreva.
2. Respeite o escopo: com seleção, mude só a seleção; sem ela, o documento relevante
   inteiro.
3. Conserte quebras de linha, markdown quebrado, escapes desnecessários e hífenes que
   deveriam ser travessões.
4. Estruture: quebre paredes de texto, transforme títulos anunciados em títulos reais e
   separe parágrafos.
5. Use ênfase e blocos com critério: código não vira citação, citação não vira código.
6. Entregue o texto formatado inteiro, não um trecho.

Material vazio bloqueia: nomeie o defeito e peça o texto.
