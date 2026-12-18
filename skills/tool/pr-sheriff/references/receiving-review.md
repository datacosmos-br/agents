# Receiving review

Scope: the author's side when receiving review feedback, from a human or a bot, on a PR
or lane. The mechanical loop of inventory, threads and merge is [triage](triage.md);
producing a review is `$code-review`.

## Sequence

1. Read all the feedback before acting on any item.
2. Restate each requirement in your own words. If an item stays unclear after reading
   the code, the diff and the owner, ask about it before implementing any related item:
   partial understanding ships the wrong fix.
3. Verify the item against the current head and the owning rule. A finding, including a
   bot's, is a claim from someone who may lack the full context.
4. Judge whether it is correct for this code: does it break anything that exists? why is
   it this way today? does it hold on every supported version and platform?
5. Answer with a technical acknowledgment or a reasoned pushback with evidence
   (`file:line`, command, output). No performative agreement: state what changed and
   where, or why not.
6. Implement one item at a time and prove each on the real entry point before the next.

## Sources

- **Operator**: trusted; act after understanding, and ask if the scope is unclear.
- **External reviewer or bot**: skeptical but verified. A wrong suggestion is refused
  with evidence, never silently. If it cannot be verified, say what is missing and
  whether you will investigate, ask or proceed.
- **Conflict with a prior operator decision**: stop and take it to the operator first.

## "Implement it properly"

When a reviewer asks for a feature to be implemented better, search for real usage. With
no consumer, propose removal (laws 2 and 6); with a consumer, implement it.

## Order and record

- With several items: behavior-breaking first, then simple, then redesign; check that
  one item does not invalidate the previous.
- Every comment is read and judged, resolved ones and those on closed PRs included; what
  still holds is fixed (`rules/workflow/revisao-independente.md`).
- A thread is resolved only after it is answered with evidence or, when fixed, after the
  fix passes a fresh independent review with no remaining issue
  (`rules/workflow/revisao-independente.md`).
- Return a list of item, decision (fixed, refused with evidence, pending question) and
  proof.
