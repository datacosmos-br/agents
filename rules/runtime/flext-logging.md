---
description: Níveis e fronteira de log da FLEXT, com o significado de cada um
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-18","route:both"]'
---

# [R0014] Log da FLEXT

Só `u.trace/debug/info/warning/error/fatal`, uma vez na fronteira do impacto.

- WARNING = anomalia sem impacto; ERROR = falha recuperada por regra.
- Daemon: ERROR no loop se a regra deixa seguir; FATAL na saída grave irrecuperável.
  Só o dono ou supervisor encerra.
- Resumo: motivo e estado dos tratados e dos saudáveis que seguem.
- INFO = normal, padrão de CLI/daemon; biblioteca não configura.
- Dispatcher: DEBUG na entrada de cada handler; TRACE opt-in = DEBUG + pilha.
- Exceção original intacta; causa/traceback em todo nível; traceback só em log/verboso.
- Ligado, DEBUG/TRACE é global; o chamador não repete. Log só via `u.*`.
