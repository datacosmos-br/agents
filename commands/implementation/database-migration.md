---
name: database-migration
description:
  Plan and execute one project-owned database migration through its canonical schema
  owner.
argument-hint: "<database and approved schema or data change>"
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","route:agent"]'
---

# [C0012] Database migration

Treat `$ARGUMENTS` as the approved database change. Stop before mutation when the
database, current schema, desired invariant, migration owner, or deployment constraints
cannot be identified from the project.

1. Read project law, schema/migration configuration, migration history, live consumers,
   deployment order, backup/restore owner, and native database gates.
2. Inspect the current runtime schema through the project-owned interface. Do not infer
   state from tests, ORM types, or generated files alone.
3. Design the forward migration and, where the project supports it, its explicit
   reversal or recovery procedure. Model locks, long-running rewrites, backfills,
   nullability transitions, indexes, concurrent writers, and version compatibility
   without leaving dual-read or dual-write residue. On a live table apply these:
   - A rename or type change is an explicit sequence inside this one approved change:
     expand (add the new shape, nullable or defaulted), establish dual-write or
     equivalent synchronization, backfill, roll out every reader and writer to the new
     shape, then a later contract migration removes the synchronization and drops the old
     shape. The contract migration lands only after every deployed consumer has
     switched; once it lands, no dual path survives.
   - A new constraint on populated data (`NOT NULL`, check, foreign key, unique) needs no
     replacement column: clean or backfill the data first, then add the constraint with
     the engine's documented online validation and lock strategy. Without an online path,
     require an approved maintenance window; stop when the deployment constraints cannot
     be met.
   - Keep schema (DDL) and data (DML) in separate migrations.
   - Backfill in bounded, resumable, idempotent batches and measure it on
     production-sized data; a migration that works on 100 rows may lock on 10M.
   - Build an index on a populated table with the engine's non-blocking form (for
     PostgreSQL, `CREATE INDEX CONCURRENTLY`, outside a transaction).
   - A migration that has run is immutable: a correction is a new forward migration, and
     code that uses a column is removed before the column is dropped. Declare any
     irreversible step as such, with its recovery owner.
4. Generate or author the migration through the declared owner, update every consumer
   and generated type, and remove superseded schema paths in the same change (for a
   staged rollout, by its contract step). Never edit
   a production database through an ad hoc client command.
5. Run the migration against an isolated representative database, validate data and
   constraints, exercise the real application path, and run all native migration, test,
   static, security, and packaging gates.

Report the observed starting schema, migration owner, forward/recovery behavior,
consumer rewiring, exact runtime evidence, and blockers. A partial migration, skipped
validation, unavailable backup owner, or failed command remains red.
