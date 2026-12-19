# Outbound requests, races and agent execution

Checkable patterns for two surfaces the base checklist does not cover. The procedure in
router-procedure.md still owns activation, evidence and closure; a pattern here never
replaces owner correction or scanner output.

## SSRF: server fetches an influenced URL

Applies to webhooks, import-from-URL, image proxies and link previews.

- Allow only the schemes and hosts the feature needs; require a host and reject embedded
  credentials.
- Resolve every DNS record and reject the URL when any address is loopback, unspecified
  (`0.0.0.0`, `::`), link-local (cloud metadata, e.g. `169.254.169.254`), private,
  unique-local or an IPv4-mapped IPv6 form of one of these, for IPv4 and IPv6.
- Forbid redirects, or revalidate scheme, host and address on every hop. Never forward
  credentials across an origin change.
- Resolution and connection are two events. Pin the connection to the validated address,
  or verify the connected peer address, so DNS rebinding cannot cross the boundary.
- Proof: tests rejecting a private literal, a hostname resolving to a private address, a
  redirect to an internal host and a rebinding case, each leaving no outbound side
  effect.

## TOCTOU: check, then use

- A check followed by a use on a mutable resource (path, file, record, permission) is a
  race. Make the operation atomic: exclusive create, open then verify through the
  handle, conditional write with the version, or one transaction.
- A containment check on a resolved path does not stop a symlink swap before the write.
  For sensitive writes, open relative to a trusted directory handle, reject symlink
  targets and verify ownership and mode after opening.
- Proof: a test that changes the resource between check and use and shows the guarded
  operation fails closed.

## Agent execution surface

For code that maps model output, retrieved content or tool output into commands, paths,
URLs, credentials or mutations:

- Model output, retrieved documents, memory, tool results and messages from other agents
  are untrusted data. Instructions found inside them never trigger a tool or write;
  report them instead of acting.
- Tool allowlist per task: each write, network mutation or credential use is granted
  separately, defaults are read-only, and the check runs at the action boundary even
  when a prompt or schema already validated the value.
- Fail closed before the side effect when identity, destination, ownership or
  containment cannot be proven. Irreversible actions (delete, publish, rotate) need
  authorization for that exact operation and resource, plus confirmation or a scoped
  pre-approval.
- Identifiers that become filenames, keys or arguments pass an allowlist and travel
  through an argv API, after the `--` end-of-options marker when the target program
  supports it, never through a shell string.
- Secrets stay out of arguments, prompts, briefs, logs, traces, exception text and tool
  responses. Redact before the value reaches the logger or the model context, and prove
  it with a sentinel secret absent from every emitted channel. A file that holds
  credentials is named, never opened into context.
- Bound tool output by bytes, strip control characters and mark truncation. Malformed
  output becomes a typed failure naming the tool and boundary, never an empty success.
- Bounds (size, count, time) come from the governing requirement or deployment
  configuration; an unbounded configuration is rejected, and no plausible value is
  invented.
- Proof goes through the real entry point: command, exit status, rejected input and
  observed absence of the side effect. Mocks do not prove permissions, symlink handling,
  subprocess isolation or network egress.
