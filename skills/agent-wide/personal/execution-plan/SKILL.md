---
name: execution-plan
description: "Transforma ideias em plano de execução com ações concretas, sequência lógica e pendências explícitas, sem expandir o escopo nem criar tarefas. USE FOR: converter ideias ou intenções em passos executáveis."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0027] Plano de execução

Converta as ideias em ações executáveis. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Cada ação é concreta e executável, com a verificação nomeada e, se toca código, os arquivos exatos; a
   sequência é lógica e as dependências são citadas.
2. Preserve intenção e escopo; não acrescente etapas sem respaldo nem vá além da ideia.
3. Responsável, prazo e dependência ausentes ficam `[TODO]`; decisão que o pedido não
   resolve vira pendência explícita, nunca escolha silenciosa.
4. O plano não autoriza criar tarefas, beads ou alterar projetos; isso exige ordem do
   operador.
5. Entrada que seja especificação segue para `spec-breakdown`.

Ideias vazias bloqueiam: nomeie o defeito e peça o material.
