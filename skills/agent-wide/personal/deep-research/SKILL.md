---
name: deep-research
description: "Produz relatório de pesquisa multifonte com citações, usando busca web via MCP. USE FOR: a pergunta exigir várias fontes autoritativas e evidência citada."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
---

# Pesquisa profunda

Produza relatórios de pesquisa completos e citados, de múltiplas fontes web, usando as
ferramentas MCP firecrawl e exa. Siga o `router procedure` completo (arquivo do projeto) e
dispare as buscas independentes juntas numa só resposta, entregue leitura e extração
de cada fonte a um leitor barato que devolve afirmações com URL, e faça uma única síntese
sobre os resumos mesclados; preserve seus donos, contratos de evidência, propagação de falha e padrão de saída
exigido.
