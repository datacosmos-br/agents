---
description:
  O tipo do projeto decide quem pode reescrever um repositório; forks seguem o
  upstream e nenhum symlink rastreado sai do repositório.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0002] Tipo de projeto e topologia de checkout

Cada repositório declara um tipo, nunca inferido: `internal_flext`, `internal` ou
`third_party_fork`. Geradores reescrevem apenas `internal_flext`, e nenhum cujo tipo
seja ilegível. Um fork segue seu upstream exceto em identidade de fonte, proveniência de
delta, integridade de artefato, configuração de deploy e prova de runtime. Código e
ferramentas internos miram o piso de runtime do manifesto nativamente, com tipos
precisos. Um repositório é `workspace` (declara `.gitmodules`) ou `standalone` e alcança
fora de si apenas por configuração declarada, nunca por symlink rastreado
([lei](../law.md) 6).
