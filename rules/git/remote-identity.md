---
description:
  Acesso remoto segue a identidade Git declarada; agentes nunca escrevem configuração SSH.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0010] Identidade remota

Acesso remoto usa a identidade Git e de forge declarada pelo repositório. Agentes nunca
reescrevem protocolos remotos, criam aliases de identidade ou escrevem a configuração
SSH ou chaves do operador; uma identidade quebrada é reparada no Git ou reportada ao
operador, nunca substituída por um remoto genérico.
