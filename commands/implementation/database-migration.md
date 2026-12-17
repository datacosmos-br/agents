---
name: database-migration
description:
  Plan and execute one project-owned database migration through its canonical schema
  owner.
argument-hint: "<database and approved schema or data change>"
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","route:agent"]'
---

# Database migration

Treat `$ARGUMENTS` as the approved database change. Stop before mutation when the
database, current schema, desired invariant, migration owner, or deployment constraints
cannot be identified from the project.

1. Read project law, schema/migration configuration, migration history, live consumers,
   deployment order, backup/restore owner, and native database gates.
2. Inspect the current runtime schema through the project-owned interface. Do not infer
   state from tests, ORM types, or generated files alone.
3. Design one forward migration and, where the project supports it, its explicit
   reversal or recovery procedure. Model locks, long-running rewrites, backfills,
   nullability transitions, indexes, concurrent writers, and version compatibility
   without adding dual-read or dual-write residue. On a live table apply these:
   - A rename, type change or new constraint is an ordered expand, backfill, contract
     sequence inside this one approved change: add the new shape (nullable or
     defaulted), backfill it, move every reader and writer, then drop the old shape in a
     later migration. The dual-write window exists only until that contract step
     removes it; no dual path survives the change.
   - Keep schema (DDL) and data (DML) in separate migrations. Add `NOT NULL` only after
     the backfill, validating the constraint without a full table lock.
   - Backfill in bounded, resumable, idempotent batches and measure it on
     production-sized data; a migration that works on 100 rows may lock on 10M.
   - Build an index on a populated table with the engine's non-blocking form (for
     PostgreSQL, `CREATE INDEX CONCURRENTLY`, outside a transaction).
   - A migration that has run is immutable: a correction is a new forward migration, and
     code that uses a column is removed before the column is dropped. Declare any
     irreversible step as such, with its recovery owner.
4. Generate or author the migration through the declared owner, update every consumer
   and generated type, and remove superseded schema paths in the same change. Never edit
   a production database through an ad hoc client command.
5. Run the migration against an isolated representative database, validate data and
   constraints, exercise the real application path, and run all native migration, test,
   static, security, and packaging gates.

Report the observed starting schema, migration owner, forward/recovery behavior,
consumer rewiring, exact runtime evidence, and blockers. A partial migration, skipped
validation, unavailable backup owner, or failed command remains red.
