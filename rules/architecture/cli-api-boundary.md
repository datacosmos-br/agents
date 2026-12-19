---
description: Uma superfície de CLI ou API delega a um serviço por portas compostas na borda; o handler não contém implementação nem efeitos externos
capsule_summary: |
  CLI/API declara entrada tipada e delega a um serviço; o handler recebe portas da raiz
  de composição, retorna Result e não lê argv, imprime sucesso ou chama sys.exit.
  Domínio não importa CLI/API. Migração de fronteira é atômica, sem compatibilidade.
metadata:
  aihub.tags: '["decision:ADR-0048","effective:2026-12-16","route:both"]'
---

# [R0003] Fronteira de CLI e API

O usuário de CLI ou API depende só da superfície declarada; a implementação fica
atrás de um serviço composto na borda.

- A entrada é um request tipado validado pela fachada; a rota liga request, operação
  e formatador, e o handler orquestra o serviço e retorna `p.Result`.
- Dependências chegam do composition root, tipadas como a menor porta que o
  consumidor chama; nada é descoberto por nome, registro, container ou global.
- Regra de negócio, IO, parsing de argv, apresentação e `sys.exit` pertencem a seus
  donos, nunca ao handler; `typer`/`click` ficam no adapter privado do framework.
- Domínio e aplicação não importam CLI, API, framework, rede, filesystem ou adapter;
  o adapter externo implementa a porta na borda.
- Uma migração de fronteira reescreve todos os consumidores e remove a construção
  antiga no mesmo candidato; não há alias, fallback, placeholder ou compatibilidade,
  e a prova é o entry point real.

Esta regra é o outcome; o procedimento vive em `$flext-cli`, `$flext-service`,
`$dep-injection` e `$clean-architecture`.
