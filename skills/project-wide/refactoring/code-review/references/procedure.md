# Evidence-backed review procedure

## Preflight

Identify the requested target and affected owner. For a repository verdict, inspect
the exact base and head, project rules, contracts, callers, tests, generated surfaces,
runtime evidence and concurrent changes. For a standalone patch, use the supplied
contract and complete hunks to judge only the visible changes. Report missing context
where it affects a finding. Never infer repository approval or test results from a patch.

If the target is empty, mixed, incomplete or inaccessible, stay read-only. Ask for
the diff or exact commit range and any missing evidence. Stop without a verdict,
side effects, a substitute range or a generic checklist.

For a PR, check the entire review history against the current diff, including author
replies and resolved threads. Validate commands before execution and preserve nonzero
exit, timeout or signal as the causal result.

## Review order

Inspect only defects supported by changed-line and owner evidence:

1. correctness, boundary values, state transitions, ordering, and concurrency;
2. authentication, authorization, tenant isolation, injection, secret exposure, unsafe
   input/output, dependencies, and data integrity;
3. failure semantics: catches, false success, warning/skip conversion, retries,
   fallback, competing or error-triggered defaults, alternate providers or credentials,
   and partial effects; canonical calculated defaults at one typed owner are not
   defects;
4. public contract, schema, persistence, API, performance, and observability
   regressions;
5. single ownership, speculative scope, duplication, dead code, unrewired
   consumers/tests, and compatibility residue.

Use the canonical `solid`, `ssot`, `yagni`, `dry`, and `simplify` owners for their
respective analysis; do not copy their rules into this review. File size, style, pattern
preference, or hypothetical future use is not a defect.

## Defect contract

For each confirmed defect provide:

- severity derived from concrete exploitability, data loss, incorrect behavior, or
  regression impact;
- exact file and changed-line evidence;
- affected owner, consumer, and runtime path;
- smallest owner-correct remediation and executable proof.

P0 and P1 block landing. A demonstrated lower-impact defect remains required work in the
reviewed change; do not convert it to an optional suggestion or deferred cleanup. If the
review is clean, state exactly what was inspected and the uncovered boundary without
claiming broader safety.

## Output

When a verdict is supported, lead with `APPROVE` or `REQUEST_CHANGES`, followed by
ordered defects and the bounded evidence. Do not implement, create follow-up work,
publish comments, or change tracker/Git state without separate authorization.
