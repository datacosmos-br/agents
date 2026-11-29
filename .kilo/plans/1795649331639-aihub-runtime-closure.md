# AI Hub runtime closure — historical handoff and remaining acceptance

**Revision:** 2026-11-29.1 · **Author:** Marlon Costa <marlon.costa@datacosmos.com.br> · Datacosmos.

> **Status: historical handoff; acceptance requires reconciliation.** AI Hub's
> [AGENTS.md selected-plan section](https://github.com/datacosmos-br/ai-hub/blob/dev/AGENTS.md)
> selects the [2026-11-21 unified agent environment plan](https://github.com/datacosmos-br/ai-hub/blob/dev/docs/plans/2026-11-21-unified-agent-environment-plan.md)
> (epic `aihub-vkb1j`) as the only execution sequence for this scope.
> This file supplies provenance and acceptance to that owner, not another work queue.

The [original 2026-11-26 handoff retained in Git](https://github.com/datacosmos-br/agents/blob/b1b1a5ba91fc253ed2a9b97c6114855ac0774c28/.kilo/plans/1795649331639-aihub-runtime-closure.md)
recorded lane `runtime/adopt-and-worktree-scope-20261125`, head `715e6c79f`,
base `deb20153e`, gateway PR #1874, a staged configuration-overlay change and
runtime failures observed then. Its incomplete timestamp `2026-11-26T00:1xZ`,
paths, gate outcomes and actor state are historical, not fresh runtime evidence.
The preserved source contains the original command output and implementation proposals.

## Governance boundary

The handoff's claim that the agents plan was complete did not transfer its remaining
requirements. [The governance closure plan](1795618996552-agents-governance-final.md)
still owns its audit and Bead acceptance. This handoff does not authorize deleting it.

[ADR-0042](../../docs/adr/ADR-0042-single-check-gate.md) owns the current agents gate
contract; AI Hub's branch-matched AGENTS, selected plan, Make catalog, configuration
and ADRs own AI Hub execution and publication, including admitted corrective host
recovery. This handoff adds no publication order or exception to those owners.
The old direct test invocation, load-based alternate gate, fixed host paths and
copied deployment sequence are retired instructions.

## Acceptance preserved for reconciliation in the selected plan

1. **Configuration overlay.** Preserve the handoff's intended same-name override
   behavior: overriding a list replaces it without duplicates, while the declared
   base-file merge semantics remain intact. The recorded implementation was
   `_AiHubConfigOverlaySource`; the recorded regression owner was
   `tests/unit/test_aihub_config_env_seam.py`, including
   `test_partial_override_preserves_every_governed_domain`.
   Resolve their current owners and prove the public configuration behavior through
   the selected plan's native validation. The old staged paths
   `src/ai_hub/_config.py`, `docs/guides/configuration.md` and that test file
   identify work to reconcile, not a current writer or permission to overwrite it.

2. **Project-less MCP discovery.** The handoff expected a healthy empty catalogue
   when a project-less session has only checkout-scoped routes, while invocation
   without its required project still fails at the proper boundary. Reproduce the
   current public listing and invocation behavior before changing it. The old
   proposal to change `catalog_tools` is not evidence that a defect still exists.

3. **Worktree permission inheritance.** Preserve Git mapping to a configured
   principal and the declared observe-before-authorize activation. Verify the
   unauthorized case, activation by a project-bearing request and subsequent
   discovery of that worktree's permitted routes. Do not remove the activation
   requirement to obtain a green result. The historical regression owner was
   `tests/unit/test_aihub_current_governed_checkout.py`; resolve its current
   owner from AI Hub before implementation.

4. **Runtime source and consumed revision.** The handoff recorded
   `runtime.source: checkout` and rejection of a frozen-console substitution.
   Current configuration and operator decisions own the actual source and entry
   point. Prove that the installed console and service consume the qualified
   integrated revision, without a lane publishing its own environment over them.
   Do not copy the handoff's absolute home path into current acceptance.

5. **Publication and service proof.** Follow the admission and order selected by
   AI Hub's current AGENTS,
   [AI Hub ADR-0030](https://github.com/datacosmos-br/ai-hub/blob/dev/docs/adr/0030-install-worktree-deploy-published-release.md)
   and selected environment plan, including the bounded recovery-first case. This
   historical handoff selects no publication mode
   or cohort and does not expand that exception. Supply the candidate, publication,
   integration and installed-runtime receipts those owners require. Runtime
   acceptance proves the configured service is active, listing and invocation
   satisfy items 2–3, the consumed revision is the intended one and the declared
   diagnostic operation succeeds. A log line with HTTP 200 alone does not prove the
   catalogue's contents or permission boundary. Resolve the service/unit and runtime
   paths from their owners, not this snapshot. Locks come only from `make upg`;
   committed inputs and publication preconditions remain those of the native owner.

6. **Duplicate history and runtime residue.** The handoff identified commits
   `1f0c28322` and `88042159e` as candidates superseded by #1874. Recheck the
   complete contribution, current integration ancestry and runtime references before
   the authorized native retirement. Preserve any unique work on the forge; Git is
   recovery, not a local backup copy. Retire test-created activation entries and dead
   worktree paths only through their declared reconciliation owner. Do not hand-edit
   runtime workspaces JSON or infer retirement from an old branch name.

## Evidence and completion

Reconcile these acceptance claims with the selected plan's existing Beads and current
implementation. Preserve the related governance identities `ag-b3hm`, `ag-t8r3`,
`ag-pwmy` and `ag-sa5q`; this file neither changes their state nor claims their
scope is complete. Record the owning item, exact source and consumed revisions,
command, directory, exit and decisive public behavior on the canonical owner.

Actor activity, store identity and coordination must be freshly established through
their declared routes. The historical mail claim and staged snapshot are not proof
of a currently active or abandoned session. An unavailable tracker/channel leaves
that evidence unresolved; it does not select a replacement endpoint or ledger.

Retirement of this handoff requires complete transfer or proven supersession of
every still-valid requirement above through the existing plan/tracker owner. Until
then it is a bounded reference, not an implementation authority or a parallel status
ledger.

## Revision history

- 2026-11-29.1 — Marlon Costa: routed the historical handoff to the selected AI Hub
  plan, preserved its unresolved acceptance and provenance, removed the false agents
  closure/deletion instruction and the superseded operational recipes. No runtime,
  Bead or plan completion claimed.
