---
name: ts-dev
description: "Desenvolve pacotes e aplicações TypeScript, sem regras de framework. USE FOR: mudar código TypeScript."
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0008","detect:marker:tsconfig.json","effective:2026-08-29","route:project","subject:ts","supersedes:skill:typescript-development","usage:router"]'
---

# [S0119] TypeScript Development

Read [the procedure](references/procedure.md) for TypeScript packages and applications. Frontend
framework behavior belongs to its detected framework skill; this bundle owns language
and runtime boundaries.

Follow the repository's compiler options, runtime, module system, package manager,
public exports, generated-code owner, and canonical commands.
