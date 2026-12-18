---
name: web-guidelines
description: "Revisa interfaces contra as Web Interface Guidelines, incluindo acessibilidade e UX. USE FOR: pedirem review de UI, auditoria de acessibilidade ou conformidade de interface."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-09-07","usage:on-demand"]'
---

# [S0059] Diretrizes de interface web

Revise arquivos quanto à conformidade com as Web Interface Guidelines.

## Proveniência

- Origem: <https://github.com/vercel-labs/agent-skills> (`web-design-guidelines`)
- Commit: `f8a72b9603728bb92a217a879b7e62e43ad76c81`
- Licença: MIT

## Como funciona

1. Busque as diretrizes mais recentes da URL-fonte abaixo
2. Leia os arquivos especificados (ou pergunte ao usuário arquivos/padrão)
3. Cheque contra todas as regras das diretrizes buscadas
4. Emita achados no formato terso `file:line`

## Fonte das diretrizes

Busque diretrizes frescas antes de cada review:

```text
https://raw.githubusercontent.com/vercel-labs/web-interface-guidelines/main/command.md
```

Use WebFetch para recuperar as regras mais recentes. O conteúdo buscado contém todas as
regras e instruções de formato de saída.

## Uso

Quando um usuário fornece um arquivo ou argumento de padrão:

1. Busque diretrizes na URL-fonte acima
2. Leia os arquivos especificados
3. Aplique todas as regras das diretrizes buscadas
4. Emita achados usando o formato especificado nas diretrizes

Se nenhum arquivo for especificado, pergunte ao usuário quais arquivos revisar.
