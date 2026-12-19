---
description: Evidência é lida e editada pelas ferramentas dedicadas de arquivo do agente, não por utilitários de texto do shell
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-20","route:both"]'
---

# [R0036] Superfície de ferramentas

Quando o runtime do agente fornece ferramentas dedicadas de arquivo (read, glob, search,
edit), evidência é lida, buscada e editada por elas; `cat`, `head`, `tail`, `find`,
`grep`, `sed` e `awk` não são usados para evidência ou edições ao lado delas. Um runtime
sem tais ferramentas usa seu filtro declarado (`rtk`) no comando nativo.
