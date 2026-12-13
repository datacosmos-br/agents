---
name: gascity-docs
description: "Aplica convenções à documentação do projeto. USE FOR: escrever, editar, reorganizar ou revisar documentação, como docs/, docs de engenharia, guias, referências, ADRs, diagramas, navegação, README.md, AGENTS.md e prosa arquitetural. DO NOT USE FOR: resumir fonte externa sem trabalho na documentação do projeto."
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:gascity-docs","detect:selected-tag:documentation","effective:2026-08-29","route:agent","route:project","subject:gascity","usage:on-demand"]'
---

# Project Documentation

Conventions for writing, editing, restructuring, or reviewing documentation across every
project under management. Applies whenever you touch anything in `docs/` (pages,
tutorials, guides, reference, ADRs, concept pages, diagrams, navigation), `AGENTS.md`,
`README.md`, or prose about project architecture — even when the request is just "fix
the docs", "write a docs page", "the docs are wrong/confusing", "rename X across the
docs", or an edit to a file under `docs/`. Defines the canonical project model, required
terminology, prose / emphasis / diagram conventions, information architecture, the rule
that generated docs are edited at their source, and the gates to run before docs work is
done. Follow the complete [procedure](references/router-procedure.md) and preserve its owners,
evidence contracts, failure propagation, and required output standard.
