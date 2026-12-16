---
name: doc-drift
description: "Compara documentação com código, configuração e docs upstream, tratando comandos como interface. USE FOR: suspeitar que a documentação está desatualizada."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
---

# Documentation drift

Compare active documentation with code, declared configuration, and canonical upstream
documentation. Treat commands and schemas as executable interfaces.

Before changing documentation, load every affected claim, canonical owner, consumer,
generator, destination, and validation command. The first missing or conflicting owner
stops with zero writes and no inferred replacement.

1. Read repository law and owner configuration.
2. Inventory commands, flags, paths, schemas, versions, and generated files.
3. Verify each claim against owning code or a pinned upstream source.
4. Remove extinct contracts and update all consumers, fixtures, and evals as one atomic
   cutover. Documentation aligns before implementation, and tests change only after
   the real behavior is proven (`rules/law.md` items 9 and 12); atomic publication
   does not reverse that order.
5. Change generated output only through its owner and prove fixed point.
6. Run native documentation, validation, and contradiction gates.

The first causal validation failure stops that invocation without an unchanged retry,
warning, alternate command, or partial convergence. Correct the owner and rerun
invalidated gates in the same cutover. Publish only the complete verified result and
require zero extinct-command, copied-schema, stale-fixture, and generated-output
residue. Tool-specific drift belongs to its owner.

Working forms: one owner per fact (a command, schema or default repeated across docs is
a clone, decided by `$dry-refactoring` as helper, FLEXT pattern or LEGITIMATE - never by
suppressing the detector); the refactor shrinks (the cutover removes the extinct
contract and its old consumer instead of leaving two live docs); adopt the current state
and fix forward (`$fix-forward`) instead of reverting concurrent documentation; and use
the harness fully - load every affected claim, owner and consumer in one batch, decide
in batches, and read remote docs through the connected MCPs.
