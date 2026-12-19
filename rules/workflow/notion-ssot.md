---
description: Com o Notion disponível, todo tema tem uma só fonte na Datacosmos HQ, com origens citadas e fatos revalidados
capsule_summary: |
  Com o Notion disponível, todo tema tem uma única página fonte na Datacosmos HQ,
  que cita a origem de cada dado; a Home é deprecated e nunca é lida, escrita ou
  usada. Antes de escrever, cobrar ou confirmar, revalide contra as fontes (e-mail
  enviado, recebido, Jira, Drive, reuniões, agenda); fato encerrado não volta como
  pergunta. Textos seguem as skills textuais. Escrita no Notion só com a conexão
  provada na HQ.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-17","route:both"]'
---

# [R0031] Notion como fonte única por tema

Ordem do operador de 17/12/2026. Delta da [lei](../law.md) para todo agente,
sessão, skill e automação que lê ou escreve conhecimento da Datacosmos quando o
Notion está disponível.

## Fonte única

- Cada tema tem uma só página fonte na Datacosmos HQ. Estado, pendências e
  histórico do tema ficam só nela; índices e outras páginas guardam no máximo
  uma linha e o link.
- A página fonte cita a origem de cada dado (e-mail, Jira, Drive, reunião,
  agenda, repositório) com link.
- A Home HQ é deprecated: nunca é lida, escrita ou usada para criar página. Só a
  HQ é fonte; duplicata é consolidada na fonte, preservando o detalhe único.

## Conexão

Antes de qualquer escrita, a conexão MCP prova ser a Datacosmos HQ: a identidade do
servidor responde Datacosmos HQ e uma página conhecida da HQ abre. Se a identidade
reportar Home, a sessão estiver deslogada ou a página conhecida não abrir: não escreva
no Notion, não crie página na Home, reporte "HQ não conectada nesta conexão MCP" com a
evidência e siga nas outras superfícies. Página do tema ausente não é desconexão: é o
caso de criação da skill. Só o operador reautoriza a integração no workspace certo.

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

Tema com duas fontes, dado sem origem, página nova fora da HQ, conexão não provada
ou pedido de confirmação de fato encerrado é violação; corrige-se na fonte, para
frente.
