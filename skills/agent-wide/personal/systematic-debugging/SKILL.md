---
name: systematic-debugging
description: "Acha a causa raiz de uma falha antes de corrigir: laço de reprodução na entrada real, hipóteses falsificáveis e prova de runtime. USE FOR: bug, gate vermelho, teste instável, saída inesperada ou regressão de desempenho de causa desconhecida. DO NOT USE FOR: agente em loop (agent-debug) ou mudança já especificada."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0051] Depuração sistemática

Uma correção sem explicação causal cria uma segunda incógnita. Ative quando a causa de
uma falha é desconhecida; o método está em [procedimento](references/procedure.md).

## Contrato

1. Leia a falha inteira e preserve a primeira causa; saída filtrada não é evidência.
2. Antes de acreditar numa medida, prove o instrumento num caso sabidamente bom.
3. Sem um comando vermelho na entrada real para o sintoma exato, não há hipótese:
   construa o laço primeiro.
4. Ranqueie hipóteses falsificáveis, cada uma com a previsão que a refuta; mude uma
   variável por sonda.
5. Corrija no dono da causa, apagando-a; sem retry, máscara ou fallback.
6. Prove o conserto repetindo o laço original; a regressão vem depois, por
   `$tdd-workflow`.

Sem laço possível, pare, liste o que tentou e peça o acesso ou o artefato que falta.
