---
name: human-style
description: "Edita texto para soar escrito por pessoa, removendo padrões típicos de IA. USE FOR: revisar ou escrever prosa que precise parecer natural e não formulaica."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:human-writing-style","usage:on-demand"]'
---

# Estilo humano de escrita

Faça com que todo texto gerado pareça escrito por uma pessoa real, não por um modelo de
linguagem.
Esta skill codifica os padrões que denunciam autoria de IA e fornece regras concretas
para
evitá-los. Technical register (ADRs, runbooks, specs) routes to `$writing-style`, which
owns
evidence-bearing prose. Siga o [procedimento completo](references/router-procedure.md) e
preserve seus donos,
contratos de evidência, propagação de falha e padrão de saída exigido.
