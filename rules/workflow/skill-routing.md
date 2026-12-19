---
description: Toda tarefa roteia antes da primeira ação para a skill de processo que a governa, refinando o pedido e fechando em estilo caveman
capsule_summary: |
  Antes da primeira ação, roteie: pedido vago, amplo ou sem aceite passa por `prompt-enhancer`
  (objetivo, escopo, aceite, uma pergunta só se necessário); construir algo novo passa
  por `superpowers:brainstorming` e `superpowers:writing-plans`; código novo segue
  `tdd-workflow`, preservando runtime antes da regressão; falha segue
  `superpowers:systematic-debugging`;
  nenhuma alegação de pronto sem `superpowers:verification-before-completion`; publicar
  segue branch → PR → revisão → merge pela regra gitflow. Toda
  saída ao operador fecha em `caveman`. Texto produzido ou transformado entra por
  `text-improvement`, roteia à skill textual da intenção e cumpre
  `communication/caveman`. Skill ausente no provedor não bloqueia: aplique o
  procedimento vigente do catálogo, respeitando seu escopo.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:both"]'
---

# [R0034] Roteamento de skills

Delta da [lei](../law.md): uma tarefa escolhe sua skill de processo antes de qualquer
efeito, e as skills de implementação vêm depois. A ordem é fixa:

| Situação                                                     | Skill de processo                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | Procedimento vigente no catálogo                                                           |
| ------------------------------------------------------------ | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| Pedido vago, amplo, multi-objetivo ou sem critério de aceite | `prompt-enhancer`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          | —                                                                                          |
| Construir ou mudar comportamento                             | `superpowers:brainstorming`, depois `superpowers:writing-plans`                                                                                                                                                                                                                                                                                                                                                                                                                                                            | `grilling` para lacunas; `doc-criteria` para design e plano                                |
| Código novo ou corrigido                                     | `tdd-workflow`; `superpowers:test-driven-development` só onde compatível com a ordem de prova do projeto                                                                                                                                                                                                                                                                                                                                                                                                                   | `tdd-workflow`: runtime antes da regressão, sem test-first                                 |
| Bug, gate vermelho, falha de causa desconhecida              | `superpowers:systematic-debugging`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         | `systematic-debugging`, `search-first`, comando `feature-development`, `verification-loop` |
| Alegar pronto, verde ou resolvido                            | `superpowers:verification-before-completion`                                                                                                                                                                                                                                                                                                                                                                                                                                                                               | `verification-loop`                                                                        |
| Publicar e aterrissar                                        | `superpowers:requesting-code-review`, depois `superpowers:finishing-a-development-branch`                                                                                                                                                                                                                                                                                                                                                                                                                                  | `pr-sheriff`                                                                               |
| Produzir ou transformar texto                                | porta `text-improvement`; skill por intenção: `text-review`, `text-formatting`, `text-structuring`, `content-simplification`, `context-explainer`, `missing-info-analysis`, `inconsistency-detection`, `argument-evaluation`, `deduplication-review`, `proposal-writing`, `summarization`, `insight-extraction`, `notes-to-document`, `status-update`, `prd-from-notes`, `spec-breakdown`, `procedure-writing`, `execution-plan`, `taxonomy-design`, `content-ideation`; demais skills textuais do catálogo pelo `USE FOR` | invariantes de [comunicar com precisão](../communication/caveman.md)                       |
| Toda saída ao operador                                       | `caveman`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                  | —                                                                                          |

Superpowers é processo, não autoridade: operador, lei e regras do projeto prevalecem
sobre o texto de qualquer skill externa. Onde o provedor não instala Superpowers,
selecione o procedimento do catálogo antes de agir; não troque de procedimento após uma
falha. `focus-recovery` preserva um plano ativo; `fail-fast` trata falhas mascaradas.
Essas skills não substituem a criação de plano nem a investigação causal.

A lista de skills de texto da tabela não é taxativa: quando a intenção corresponder a
outra skill textual do catálogo (por exemplo `article-writing`, `changelog`,
`brand-voice` ou `investor-materials`), selecione-a pelo `USE FOR`.

O ciclo de contexto que abre e fecha toda sessão é da regra
[context-record](context-record.md): ler no início, gravar ao descobrir e atualizar
antes de compactar, trocar de lane ou fechar; `session-preflight` o executa na
abertura e `release-closeout` no fecho.

O ciclo de entrega (branch, PR, revisão, merge no head verde) é da
[regra de branch e PR](../git/gitflow-branch-pr.md); esta tabela só escolhe a skill.
