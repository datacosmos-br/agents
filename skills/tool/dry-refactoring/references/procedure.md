# dry-refactoring — comparison and extraction procedure

## Comparison boundary

Use eight lines and strict mode unless the selected project explicitly owns a different
floor. Resolve the project gate before ad-hoc flags. Changing its threshold, mode,
formats, ignores, or reviewed file set invalidates prior green output and requires
complete triage.

Record the before count from the campaign baseline at
`~/tmp/opencode/campaign/jscpd/<scope>/jscpd-report.json` - working state, never
authority - for the same scope and configuration; a different scope or flag set makes
the comparison invalid.

For cross-repository work, materialize committed integration refs into a worktree
sibling snapshot on the destination filesystem. Archive each recorded submodule commit
from its own object database. Never substitute dirty checkout state, another branch,
`/tmp`, or a local default. Report the exact ref or commit used for every snapshot.

After integration, rerun the exact comparison with the selected executable's documented
nonzero-on-clone option. Any clone without a recorded decision is red. A baseline or
threshold suppression is not a completion mechanism. Textual reduction alone is not
success: record the merged commit, command, working directory, exit code, before/after
counts, and runtime proof before closing the increment.

## Triage

Classify every reported pair before editing and end in exactly one decision:

- **helper** - semantic duplication: same behavior, contract, error policy, and current
  consumers; extract at the existing canonical owner;
- **FLEXT pattern** - the copy is a canonical projection or a generated/historical
  shape: adopt the canonical pattern, edit or regenerate the writable owner, and never
  patch a generated copy;
- **LEGITIMATE** - intentional similarity: distinct fixture (tests may differ in setup,
  error, or invariant), preserved historical evidence, or tokenizer false positive
  (unrelated Markdown, YAML, configuration, or prose shape). Keep both copies and write
  the reason.

LEGITIMATE entries remain documented evidence outside detector suppression. If triage
is incomplete, fail closed with zero edits.

**Extract function** — the duplicate is a block of logic: move it to one shared function
called from both sites.

**Extract module/utility** — the duplicate spans files in different domains: move shared
logic to a utility file and import it.

**Extract constant or config** — repeated data or configuration.

**Template/base class** — structural duplication (repeated class shape).

Always:

- update all call sites, not just the two jscpd reported;
- keep tests passing after the refactoring;
- give the extracted abstraction a clear, descriptive name;
- keep the refactor shrinking: the extracted owner deletes at least as many lines as it
  adds, otherwise re-decide;
- rerun with the exact comparison configuration and prove a recorded decision for every
  clone, with no undecided or new clone.
