---
name: pr-sheriff
description: "Verifica revisões, CI e condições de merge e responde a comentários de review com verificação antes de agir. USE FOR: triar ou integrar PRs no repositório selecionado ou receber feedback de review. DO NOT USE FOR: revisar só um diff ou varrer uma organização."
allowed-tools: Bash(ai-hub run -- ai-hub *), Bash(ai-hub run -- gh *), Bash(ai-hub run -- git *)
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:pr-sheriff","effective:2026-08-29","route:agent","subject:github","usage:on-demand"]'
  author: .agents
  version: 3.1.0
---

# [S0140] PR Sheriff

Activate only for explicit pull-request triage, landing or receiving review feedback in
one repository selected by active configuration. Never infer a repository or scan an
organization. Follow the complete [procedure](references/router-procedure.md) and
preserve its owners, evidence contracts, failure propagation, and required output
standard.

Resolve repository ownership and association from active local configuration; AI Hub may
supply that metadata but is not an SSH or credential gate. Collect PR evidence with
`ai-hub run -- gh` and `ai-hub run -- git` using their current configuration. Never run
a Python helper directly or through its shebang, and never create, include, or edit
`~/.ssh/config`.

Use the [PR Sheriff review triage](references/triage.md) procedure for the mechanical
loop, decision rules, and landing traps; preserve the canonical router contract.

To receive and answer review feedback (verify before implementing, push back with
evidence, ask about an unclear item), use
[receiving review](references/receiving-review.md).
