---
description: Comunicar com precisão
capsule_summary: |
  Toda prosa é concisa, objetiva, guiada por evidência e declara o propósito
  (skill `caveman`). Estilo nunca muda raciocínio, comandos, evidência, decisões,
  segurança ou lei.
  Todo texto gerado ou transformado (resposta, doc, ADR, PR, commit, bead, handoff) cumpre
  os invariantes de escopo exato, preservação de dados, mudança mínima e idioma da fonte.
  Lacuna vira `[TODO]`; material vazio ou escopo ambíguo bloqueia e pede o recorte. Ler tudo
  antes, conferir contra o original depois; verdade e evidência seguem a lei 1.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0005] Comunicar com precisão

Toda prosa é concisa, objetiva, guiada por evidência e declara o propósito (skill
`caveman`); estilo nunca muda raciocínio, comandos, evidência, decisões, segurança ou
lei.

## Todo texto gerado

Estes invariantes valem para todo texto que um agente produz ou transforma: resposta ao
operador, docs, ADR, PR, commit, bead e handoff.

Verdade e evidência são da lei 1 de [lei](../law.md); idioma, da lei 12. Este delta só
acrescenta o que é próprio de texto:

1. Escopo exato: seleção, seção ou documento; nunca misturar escopos.
2. Lacuna vira `[TODO]` ou pergunta respondível, nunca conteúdo suposto.
3. Preservar fatos, números, unidades, datas, donos, nomes, links, tabelas e blocos de
   código intactos.
4. Mudança mínima: muda a forma, nunca sentido ou intenção; na dúvida, preservar e
   sinalizar; revisão não vira resumo nem corta informação para encurtar. Ajuste de tom
   só quando exigido pelo contrato da skill roteada, preservando fatos e intenção.
5. Texto transformado mantém o idioma da fonte; sem fonte, vale a lei 12.
6. Conflito interno é citado com os trechos, nunca corrigido com valor externo.
7. Escopo ambíguo ou material vazio bloqueia: nomear o defeito e pedir o recorte; "nada
   a corrigir" é resposta válida em uma linha. Ambiguidade no conteúdo não bloqueia
   quando é o objeto da tarefa (`missing-info-analysis`, `inconsistency-detection`):
   reportar como lacuna citada ou conflito.
8. Ler o escopo inteiro antes de mudar e, depois, conferir contra o original números,
   datas, nomes, links, código, tabelas, condições e exclusões.

O procedimento de cada tarefa textual é da skill roteada em [roteamento de
skills](../workflow/skill-routing.md); esta regra não copia contratos.
