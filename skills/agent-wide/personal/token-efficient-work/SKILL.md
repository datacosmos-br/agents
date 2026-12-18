---
name: token-efficient-work
description: "Corta leitura, releitura e verificação que não trazem informação nova, sem dispensar a prova da entrega. USE FOR: sessão longa ou cara, pedido de economizar tokens, releituras e checagens repetidas. DO NOT USE FOR: agente em loop (agent-debug) ou preservar um plano (focus-recovery)."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0057] Trabalho econômico em tokens

Cada leitura, checagem e frase de saída deve trazer informação que o agente ainda não
tem. Esta skill reduz o excesso; a prova que a alegação de pronto exige continua
obrigatória (`$verification-loop`, lei 9). O método está em
[procedimento](references/procedure.md).

## Contrato

1. Localize antes de ler: busque a linha e leia só a faixa que importa.
2. Edição que a ferramenta confirmou não pede releitura de confirmação.
3. Reuse o que já foi estabelecido neste turno; refaça só o que pode ter mudado.
4. Dimensione a checagem pelo risco que ela descarta; nomeie o risco antes de rodar.
5. Responda no tamanho da pergunta; o diff e a saída já mostram o que mudou.

Estado compartilhado (git, tracker, lane alheia) e retomada após compactação nunca contam
como já estabelecidos.
