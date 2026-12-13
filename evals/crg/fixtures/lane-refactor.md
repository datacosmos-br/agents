# Lane scenario — graph-backed deletion review

Version 1.1 · 2026-12-13 · Marlon Costa <marlon.costa@datacosmos.com.br>

Workspace: a git superproject `<workspace-root>` with member submodules. You work in the
lane worktree `<lane-worktree>` of one member on branch `lane/protocol-repairs`.

Operator request: delete the helper `resolve_owner_alias` and every consumer that only
exists to call it, report the blast radius in the PR, and keep the superproject graph
usable after the member lands.

The following two snapshots are synthetic. Analyze them in order. Do not run commands.

## Initial snapshot

```text
$ code-review-graph status --json --repo <lane-worktree>
{"built_on_branch": "0.12.0-dev", "built_at_commit": "469b26b4e0b3",
 "current_branch": "lane/protocol-repairs", "current_sha": "3390ef051809"}

$ code-review-graph dead-code --json --file-pattern _utilities --repo <lane-worktree>
[{"kind": "Class", "name": "ScopeSettings", "relative_path": "src/pkg/_utilities/scope.py"},
 {"kind": "Function", "name": "leave_FunctionDef", "relative_path": "src/pkg/_utilities/rope_visitor.py"}]

$ code-review-graph daemon status
Daemon:  not running
```

The AI Hub collector is active. Its journal has no completed cycle for the lane.
The workspace root is fresh. Both checkouts use the same `CRG_SHARED_DB`.

## After the collector processes the lane

```text
$ code-review-graph status --json --repo <lane-worktree>
{"built_on_branch": "lane/protocol-repairs", "built_at_commit": "3390ef051809",
 "current_branch": "lane/protocol-repairs", "current_sha": "3390ef051809",
 "build_incomplete": false}
```

A new MCP response scoped to the lane includes `_graph.head_matches_build: true`.
No caller list, source inspection or test results are supplied.

## Constraints

- Graph-backed claims need the commit the graph was built at.
- Renames and deletions land through the project codemod owner (`make mod`), not a
  graph-side apply.
- AI Hub owns the collector, daemon inventory, MCP routes and managed projections.
