---
description:
  Um fork gerenciado se versiona como o release upstream medido mais um sufixo local.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0008] Localidade da versão do fork

A versão de um fork gerenciado é o último release publicado do upstream mais um sufixo
local: `+dc.N` (PEP 440) para Python, `-fc.N` onde o ecossistema usa essa forma. Esse
release é medido da API de releases, tags ou manifesto do upstream no corte do release
do fork, nunca recuperado da memória nem tirado de branch, PR ou rascunho. N cresce um
por release do fork e reinicia em 1 quando um novo release upstream é mesclado com
`git merge --no-ff`. Todas as superfícies de versão concordam, e testes e docs usam o
esquema atual ou uma versão explicitamente falsa, nunca uma inventada.
