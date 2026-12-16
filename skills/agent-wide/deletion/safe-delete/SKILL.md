---
name: safe-delete
description: "Apaga só alvos exatos e com dono, em cutover atômico com contrato de recuperação. USE FOR: remover código, arquivos, artefatos ou caminhos substituídos, ou aposentar uma lane."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-10-01","usage:on-demand"]'
  version: 2.0.0
---

# Exclusão segura

Apague só alvos exatos e com dono, com contrato explícito de recuperação. Esta skill
também vale quando um cutover aprovado substitui código rastreado: a substituição, a
religação de consumidores e a exclusão são uma mudança atômica, nunca sequência de
compatibilidade ou rollback. Aposentadoria de fonte rastreada mantém o histórico Git em
vez de cópias de backup e preserva WIP atual e efeitos publicados (`rules/law.md` itens
6
e 11); estado não rastreado, estrangeiro, vivo ou de propriedade ambígua mantém suas
próprias checagens exatas de propriedade e recuperação. Siga o [procedimento
completo](references/router-procedure.md) e preserve seus donos, contratos de evidência,
propagação de falha e
padrão de saída exigido.
