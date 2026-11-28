---
description: Declared verbs call native tools; locks, heavy runs, deadlines, test verbs, delivery
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# Canonical commands

Every operation runs through declared verbs, each a thin call to its native tool that
does only its own operation ([law](../law.md)); a change is validated by its owner's
scoped command, and gates cover source, tests, examples and scripts alike. Configuration
declares the newest versions and only the upgrade verb locks them; every other verb
installs from the committed locks, offline. Heavy jobs pass host admission at idle
priority; under load a run narrows, never waits. A pull-request gate fits
`gates.pr_budget_minutes` (`config/governance.json`). Every command runs under a
deadline, the 120-second bound of `operator-order-2026-10-24-make-always-with-timeout`
unless its project declares tighter, and a timeout is a failure fixed at its cause. Test
verbs: the incremental one runs Testmon on its persistent database, replaced only by its
schema migration; the full one runs without it and alone states a suite's time. An empty
run is an integrity-checked cache hit. The complete native test suite must finish within
240 seconds of wall time, subject to any stricter declared deadline. An individual test
taking more than 2 seconds, including setup and teardown, requires causal profiling and
verified optimization. Every test has a hard 20-second limit
(`operator-order-2026-11-15-ci-test-budget`). A generated file names its writer and
regeneration command; a tool-written block changes only through that tool and loses to
any rule it contradicts. Text for a tracker, forge or mail comes from a file (`--file`,
`--body-file`, or `xargs -0 -a <file>` when the CLI has no file flag). Shell
invocations run one plain governed command per call, typed without an `rtk` prefix (rtk's
own hook rewrites eligible commands and never rewrites `git`), with no `;` chaining, pipes,
`&`, `/dev/null` or file redirections, `cd`, `env -C` or a tool's `-C` (a lane runs with
its worktree as working directory, direnv and rtk automating;
`operator-order-2026-11-21-worktree-cwd-only`), or `||` fallback, and never bypass a hook.
A nested shell (`sh -c`, `bash -c`) is not a plain command, and a refused verb or a
denied action is repaired at its owner, never replaced by a raw fallback.
Work a declared verb owns (`python`, `ruff`, `pyrefly`, `uv`, `pip`, `pipx`, `mise`,
`pytest`) runs through that project's `make` or CLI verb; a missing capability extends
that owner. `make setup` only bootstraps and installs the committed locks: it trusts,
syncs and `direnv allow`s a new worktree on its own, host load never refuses it, and
every verb or tool that rewrites an `.envrc` re-allows it
(`operator-order-2026-11-21-setup-self-sufficient`); never run
silent commands exceeding 10 seconds without progress, and use the project's worktree
sweep verb for worktree/branch cleanup.

Delivery (operator order, 2026-11-21): the commit hook and the integration CI run the
gates; a session never reruns fix, fmt, check, tests or mod as separate steps before a
commit or push. A unit goes commit (the hook gates it), `git merge --no-ff` of the
integration tip, push, pull request; a red check is fixed at its cause in the same lane
and the green head merges without `--admin`. The upgrade and generation verbs run only
when dependencies or generated surfaces change; a full `make mod` or the full test verb
runs only when ordered. Waiting on a gate queue, CI or a landing runs in the background
or a subagent while the session keeps working. A red integration branch is repaired,
adopting its owning lane when that lane is not landing, never waited on; "pre-existing"
and "another lane's" are no reason to stop, warnings included, and done follows
[law](../law.md) 8–10.
