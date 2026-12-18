---
name: webapp-test
description: "Testa uma webapp local no navegador: login, erros de console e fluxos. USE FOR: validar uma aplicação web local de ponta a ponta."
license: Apache-2.0
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0038","detect:dependency:python:playwright","effective:2026-09-07","extends:playwright-e2e","route:project","subject:playwright","subject:web","usage:on-demand"]'
---

# [S0145] Local web application testing

Compose $playwright-e2e and resolve the current application's public behavior,
authentication boundary, native test command and browser ownership first.
Use that project command for execution; a bundled script is not a substitute
for its guards, runtime or acceptance evidence.

Inspect the DOM before choosing selectors, wait for observable readiness and
exercise the real user flow. Preserve console errors and failed requests.
Snapshots and a successful page load alone do not prove the changed behavior.
Use these examples as references, not copied project infrastructure:

- [Console capture](examples/console_logging.py)
- [Element discovery](examples/element_discovery.py)
- [Static HTML](examples/static_html_automation.py)

## Server helper boundary

The public helper is [with_server.py](scripts/with_server.py). Read its declared
help and source when auditing or diagnosing it; no instruction forbids source
inspection. Its required contract is exact argv/cwd preservation, visible streams,
bounded readiness and cleanup of owned processes on failures and termination.
Shell expansion and another framework runtime are not required to execute argv.

The asyncio helper meets that contract in real execution: each server and the
trailing command run in their own process group; the trailing return code is
propagated; a readiness timeout raises with its traceback; and a trailing failure
or a SIGTERM, SIGINT or SIGHUP stops every owned group, descendants included,
before the helper exits with the native signal status. Repair this helper's
author; do not create a second runner in the application.

## Provenance

- Origin: <https://github.com/ComposioHQ/awesome-claude-skills> (`webapp-testing`)
- Commit: `92568c1edaff1bde5371154f036d959346c145a8`
- License: Apache-2.0
