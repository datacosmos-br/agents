---
name: flext-config
description: "Decide onde um valor vive no FLEXT: FlextSettings (ambiente) ou FlextConfig (YAML). USE FOR: tocar settings, config/*.yaml, placeholders de expansão ou o singleton de config. DO NOT USE FOR: modelagem Pydantic genérica, troca de schema, composição result-railway ou serviço sem pergunta de settings/config."
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0038","detect:dependency:python:flext-core","detect:selected-tag:flext","effective:2026-09-17","extends:flext-development","route:project","subject:flext","subject:python","usage:on-demand"]'
---

# [S0070] FLEXT settings vs config ownership

Activate when a FLEXT project task decides where a value lives - `FlextSettings`
external inputs (environment variables, `.env`, nested sources) versus `FlextConfig`
governed YAML `config/*.yaml` - or touches expansion placeholders, the `fetch_global`
singletons, repointing settings/config in tests, or how a service may consume them. Do
not activate for generic Pydantic modeling, schema cutover, result-railway composition,
or service composition that raises no settings/config ownership question.

Compose `$flext-development` first; it already composes `$py-dev` and `$solid`. This
skill owns only the settings/config ownership delta.

Read the [ownership procedure](references/procedure.md). Settings loads external inputs and stays
mutable through its owner (`fetch_global`/`update_global`/`clone`); config derives one
validated frozen root from governed YAML and is read-only. The composition root binds
 these owners and injects validated values into services. Services neither read global
 facades nor fetch their singletons, inspect `os.environ` or `Path.home`, or re-parse
 files. Placeholder residue, a patched config ClassVar, or a second answer to
 one directory question fails before effects.
