---
name: safe-delete
description: "Apaga só alvos exatos e com dono, em cutover atômico com contrato de recuperação. USE FOR: remover código, arquivos, artefatos ou caminhos substituídos, ou aposentar uma lane."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-10-01","usage:on-demand"]'
  version: 2.0.0
---

# [S0003] Exclusão segura

Apague só alvos exatos e com dono, com contrato explícito de recuperação. Esta skill
também vale quando um cutover aprovado substitui código rastreado: a substituição, a
religação de consumidores e a exclusão são uma mudança atômica, nunca sequência de
compatibilidade ou rollback. Aposentadoria de fonte rastreada mantém o histórico Git em
vez de cópias de backup e preserva WIP atual e efeitos publicados (`rules/law.md` itens 6
e 11); trabalho de outro ator é adotado e terminado pelo protocolo de coordenação, e dado
observado sem dono é consolidado com proveniência. Propriedade resolvida não é refúgio: o
que foi substituído sai. Preservar é estado temporário com dono e próximo passo, nunca
fecho. Siga o [procedimento completo](references/router-procedure.md) e preserve seus donos, contratos de evidência, propagação de falha e
padrão de saída exigido.

## Limite e evidência da remoção

- Mapeie os consumidores antes de apagar (inclusive chamadas internas no mesmo dono) e
  declare o limite: uma tool de uso manual e um MCP publicado permanecem só até o
  substituto ser provado; provado, saem no mesmo cutover
  (`rules/architecture/change-admission.md`). Extermínio é o default: manter exige
  consumidor atual nomeado e prova de que ainda precisa do alvo.
- Ao aposentar refs, branches ou lanes, nunca invente um OID a partir do sha curto:
  leia do `git rev-parse` ou do `headRefOid` da PR.

