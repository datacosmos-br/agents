---
name: text-improvement
description: "Porta de entrada para melhorar textos e organizar conteúdos: lê o material, diagnostica o que impede entender, navegar ou executar e encaminha à skill certa por intenção. USE FOR: pedido de melhorar, organizar ou limpar notas, docs, ADRs, planos, handoffs ou páginas quando a intervenção ainda não está definida."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0054] Melhoria de texto

Diagnostique o material e encaminhe à skill de texto certa; não reescreva por conta
própria. O método está em [procedimento](references/procedure.md).

## Contrato

1. Leia tudo e delimite o escopo: a seleção indicada, senão a seção ou o documento
   identificado; nunca misture escopos. Material ausente se pede.
2. Registre finalidade, público, origem e estado do material; o leitor acha o que
   precisa?
3. Separe observado, hipótese e não verificado; amostra declarada não é inventário.
4. Encaminhe por intenção, nesta ordem: entender (`context-explainer`,
   `notes-to-document`, `insight-extraction`), organizar (`text-structuring`), enxugar
   (`content-simplification`, `deduplication-review`), revisar (`text-review`), formatar
   (`text-formatting`), checar (`inconsistency-detection`, `missing-info-analysis`,
   `argument-evaluation`), resumir (`summarization`).
5. Análise e proposta vão à conversa; só edita o original quando a melhoria direta foi
   autorizada, sem cópia paralela. Dúvida sobre autorização se esclarece antes de
   gravar.
6. Histórico, decisão, contrato e transcrição não se tratam como prosa comum; título
   igual não prova identidade. A verdade dos fatos segue `rules/law.md` (lei 1).

Escopo ausente, material vazio ou ilegível bloqueia: nomeie o defeito e peça o recorte.
