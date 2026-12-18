# Evidence-based architecture documentation

## Frame the artifact

State its audience, question, scope, observed revision, and authoritative sources.
Separate current behavior, approved decisions, and proposed changes. If the repository
has a documentation owner or template, use it.

Load and validate the complete source, owner, revision, template, destination, and
verification set before writing. The first missing, conflicting, or inaccessible
prerequisite stops with no partial note, diagram, ADR, or inferred replacement source.

## Describe the system

1. Identify each component, its owner, responsibility, trust boundary, and maintained
   interface.
2. Trace critical flows from input through validation, transformation, storage, output,
   failure handling, and observable signals.
3. Link to schemas and interfaces at their owner. Summarize their role without copying
   definitions that can drift.
4. Add the smallest useful diagram when boundaries, dependencies, lifecycle, state
   transitions, or data flow are materially clearer visually. Ensure every node and edge
   is supported by a cited source.
5. Record operational constraints only when configuration or runtime evidence proves
   they are maintained behavior.

For a consequential decision, use the project's ADR owner and record context, considered
options, the chosen decision, consequences, and supporting evidence. Do not turn an
undocumented inference into a decision record.

### Decision content

Write an ADR only when the decision is hard to reverse, would surprise a future reader
without its context, and came from a real trade-off with genuine alternatives. If one of
the three is missing, record nothing or fold the fact into the owning document.

The template belongs to `doc-criteria`; the content it must carry is:

- the forces and constraints at play (deadline, load, team, cost) stated up front, and
  the deciders who must sign off;
- two or more named options, each assessed on the same dimensions that matter here
  (complexity, cost, scalability, operability, familiarity) with its strengths and
  weaknesses, including the option of changing nothing;
- the trade-off analysis that links the chosen option to the stated forces, in prose,
  not a score;
- consequences in three parts: what becomes easier, what becomes harder, and what must
  be revisited and when;
- follow-up actions, each pointing to its owning tracker item rather than living in the
  ADR.

A superseded decision keeps its record and points to the one that replaces it.

### Ubiquitous language

Keep a glossary of the domain terms the code and the people use, owned by the project's
documentation owner and linked, not copied, from other documents.

- One canonical term per concept, a one-line definition and the terms to avoid for it.
  Resolve a fuzzy or overloaded word ("account" as customer or as user) before it
  spreads.
- Check each stated behavior against the code. A contradiction between the glossary or a
  claim and the implementation is surfaced and settled before the text is published.
- The glossary holds meaning only: no implementation detail, plan or decision rationale.
  Update it when a term is resolved, not in a later batch.

## Verify

Resolve links and identifiers, compare diagrams with the owning configuration, and
exercise the selected representative runtime path. The first causal command failure
stops without retry or substitute evidence. Publish the complete verified artifact
atomically and leave no draft, copied schema, or superseded diagram residue. Keep plans,
rollout status, and task tracking in their owning surfaces.
