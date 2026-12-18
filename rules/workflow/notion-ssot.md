---
description: Com o Notion disponível, todo tema tem uma só fonte na Datacosmos HQ, com origens citadas e fatos revalidados
capsule_summary: |
  Com o Notion disponível, todo tema tem uma única página fonte na Datacosmos HQ,
  lida antes de agir e atualizada ao descobrir, que cita a origem de cada dado; conteúdo
  na Home HQ migra para a HQ com link à origem. Antes de escrever, cobrar ou confirmar,
  revalide contra as fontes, e-mail enviado primeiro;
  fato encerrado não volta como pergunta
  (`operator-order-2026-12-17-notion-hq-ssot`).
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-17","route:both"]'
---

# Notion como fonte única por tema

Ordem do operador de 17/12/2026. Delta da [lei](../law.md) para todo agente,
sessão, skill e automação que lê ou escreve conhecimento da Datacosmos quando o
Notion está disponível.

## Fonte única

- Cada tema tem uma só página fonte na Datacosmos HQ. Estado, pendências e
  histórico do tema ficam só nela; índices e outras páginas guardam no máximo
  uma linha e o link.
- A página fonte cita a origem de cada dado (e-mail, Jira, Drive, reunião,
  agenda, repositório) com link.
- Página ainda na Home HQ é migrada para a HQ, com a propriedade de origem
  apontando à página antiga; duplicata é consolidada na fonte, preservando o
  detalhe único.

## Fatos atuais

- Antes de escrever, sugerir, cobrar ou pedir confirmação, revalide contra as
  fontes nesta ordem: e-mail enviado pelo operador, e-mail recebido, Jira,
  Drive, reuniões e agenda. O que o operador enviou é o que vale.
- Fato encerrado não volta como pergunta nem como pedido de confirmação; o
  registro de decisões da HQ é a referência.
- Fato é o que foi visto na fonte; inferência é marcada como tal.

## Texto

Toda página criada ou revisada segue as skills textuais roteadas em
[roteamento de skills](skill-routing.md) e os invariantes de
[comunicar com precisão](../communication/caveman.md).

## Enforcement

Tema com duas fontes, dado sem origem, página nova fora da HQ ou pedido de
confirmação de fato encerrado é violação; corrige-se na fonte, para frente.
