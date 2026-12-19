---
globs: ["*.ts", "*.tsx", "**/*.ts", "**/*.tsx", "tsconfig.json"]
description: Fatos de TypeScript que seu compilador e linters não impõem
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0023] TypeScript

O runtime, versão do TypeScript, sistema de módulos, gerenciador de pacotes e framework
declarados pelo projeto se aplicam; nenhuma arquitetura de outro repositório é imposta.
O compilador roda os checks mais estritos que o projeto suporta, sem `any`, casts não
verificados ou supressões em bloco. Nulabilidade é explícita, e dados não confiáveis são
validados uma vez na fronteira pelo dono de schema declarado pelo projeto. Vínculos e
dados são imutáveis onde prático, e o fluxo assíncrono usa `async`/`await`. O resto é a
[lei](law.md).
