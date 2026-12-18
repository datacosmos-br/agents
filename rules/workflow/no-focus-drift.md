---
description: Sem desvio de foco - item em voo fecha num estado durável antes de qualquer troca de frente, com status declarado e gancho de retomada
capsule_summary: |
  Se não for possível concluir tudo o que foi acordado, conclua o item em andamento
  até um estado durável (commit/save ou registro no cursor), ajuste o status
  declarado e deixe o gancho com plano e status para retomar o que falta. Nunca
  troque de foco com item em voo pela metade. Pendência não é repassada: resolve-se,
  ou se registra o bloqueio exato com dono e próximo comando e segue o resto.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-18","route:both"]'
---

# Sem desvio de foco

Aplica-se a toda sessão de agente. Decisão do operador de 2026-12-18. Projeção das
regras donas [higiene de execução](execution-hygiene.md) e [doutrina de entrega do
agente](agent-delivery-doctrine.md).

- **Item em voo fecha durável.** Antes de trocar de frente, o item aberto chega a um
  estado que outra sessão retoma sem adivinhação pelo [ciclo de contexto](context-record.md)
  - bead, memória no OpenViking e cursor em disco -, nunca só um deles.
- **Status declarado é o medido.** O relato nomeia o que fechou, o que falhou (exit e
  saída decisiva) e o que ficou pendente - nunca maquia resultado.
- **Gancho de retomada.** Plano e status ficam escritos com o próximo comando exato;
  adiar sem cursor é proibido.
- **Sem repasse.** Pendência não é empurrada a outro agente nem ao operador: ou se
  resolve, ou se registra e escala o bloqueio exato (dono, comando que falha, o que
  libera) e se continua o que não depende dele.
