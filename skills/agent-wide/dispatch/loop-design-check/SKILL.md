---
name: loop-design-check
description: "Projeta ou revisa um loop recorrente de agente contra meta indecidível, verificação por aparência, critério burlável, ambiguidade em execução e contexto velho. USE FOR: escrever ou auditar um loop autônomo. DO NOT USE FOR: tarefa única, poll simples ou loop que já falhou (agent-debug)."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-17","usage:on-demand"]'
---

# [S0005] Desenho e revisão de loop

Um loop só devolve o que alguém definiu como pronto: dê-lhe uma meta que uma máquina
decide, um juiz que não é o réu e um freio. O método está em
[procedimento](references/procedure.md).

## Contrato

1. Só vale um loop para trabalho recorrente com verificação automatizável; tarefa única
   se faz direto.
2. A meta tem critério de pronto decidível por comando e fronteira do que o loop não pode
   fazer; sem fronteira, o critério é burlável.
3. O juiz é independente de quem constrói, determinístico e prefere conferência contra um
   fato externo a asserção própria.
4. Quem constrói não altera o critério de aceite.
5. Todo loop tem limite de tentativas, parada dura e escalada ao operador.
6. Esclareça toda ambiguidade antes de lançar; o loop não pergunta no meio da execução.

Sem meta nem critério de pronto, o desenho bloqueia: peça o resultado esperado.
