---
name: lane-guard
description: "Garante formas de comando da lane, evidência de gate e preservação de saída. USE FOR: rodar git, make ou bd numa lane governada."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-09-03","supersedes:skill:bash-guard-lane-execution","usage:router"]'
  version: 1.0.0
---

# [S0105] Bash Guard Lane Execution

Use the selector-free root Make contract of `rules/workflow/canonical-commands.md`:
plain `git` and `make` from the session's checkout (its worktree when isolated). Run
`bd` from the session's checkout; `BASH_ENV` loads its environment.
Preserve exact verb, worktree, exit code, decisive output, warning, and stderr. A guard
denial remains RED and is corrected at the command owner; it never authorizes a raw
tool, alternate checkout, hidden selector, retry, or partial-success claim.

## Command evidence

- Capture the process's own exit status (the runner's returned code, or `$?` read
  immediately after the command), never a pipeline's last stage: `if cmd | tail`
  reads `tail`'s status.
- A timeout of the interface does not end the process: list active scopes or jobs
  before repeating a long command, and stop only your own duplicate.
- Remove a temporary probe in the same turn that added it: verify the path is gone
  and the worktree status unchanged, not only the tracked diff.

