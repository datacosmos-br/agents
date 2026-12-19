---
name: deep-research
description: "Produz relatório de pesquisa multifonte com citações, usando busca web via MCP. USE FOR: a pergunta exigir várias fontes autoritativas e evidência citada."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
---

# [S0026] Pesquisa profunda

Produza relatórios de pesquisa completos e citados, de múltiplas fontes web, usando as
ferramentas MCP firecrawl e exa. Siga o
[procedimento completo](references/router-procedure.md) e dispare as buscas
independentes juntas; com dispatch autorizado ($dispatch-agent), a extração por fonte
vai a um leitor barato que devolve afirmações com URL, e uma única síntese roda sobre os
resumos mesclados. Preserve seus donos, contratos de evidência, propagação de falha e
padrão de saída exigido.
