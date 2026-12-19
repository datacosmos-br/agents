---
name: nextjs-turbopack
description: "Trata bundler, cache, startup, HMR e build de produção em Next.js. USE FOR: mudar ou diagnosticar esses comportamentos em projeto Next.js detectado. DO NOT USE FOR: lógica de componentes ou rotas sem relação com bundler, cache, startup, HMR ou build."
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0008","detect:dependency:npm:next","effective:2026-08-28","route:project","subject:nextjs","subject:turbopack","usage:on-demand"]'
---

# [S0077] Next.js and Turbopack

Activate only when the detected Next.js project and requested path involve its bundler,
cache, development startup/HMR, or production build behavior.

Before effects, resolve the pinned Next.js version, package/lock owner, scripts,
config/plugins, selected bundler for each command, deployment contract, cache and
artifact owners, current error, official documentation for that exact release, baseline
measurements, and native gates. Missing evidence stops with zero effects.

Change only the script/config owner that explicitly selects the wrong path. Do not guess
flags, delete `.next`, add a Webpack/Turbopack alternate after failure, upgrade
versions, change routers/components, or enable analyzers without a current requirement
and compatibility proof.

Measure cold start, HMR, unchanged restart/cache reuse, and production build as separate
contracts. Preserve the first command failure unchanged and publish no partial artifact.
Report the material script/config change, measurements, exact commands/exits/output,
cache identity, and zero residue.
