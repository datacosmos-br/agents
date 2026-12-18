---
name: flutter-dev
description: "Desenvolve pacotes Dart e aplicações Flutter detectados pelo manifesto. USE FOR: mudar código Dart ou Flutter."
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0008","detect:dependency:dart:sdk:flutter","effective:2026-08-29","route:project","subject:dart","subject:flutter","supersedes:skill:flutter-development","usage:router"]'
---

# [S0076] Flutter Development

Read [the procedure](references/procedure.md) for Dart packages and Flutter applications detected
through their package manifest.

Follow the declared Dart and Flutter SDK constraints, package manager, analysis
configuration, architecture, state owner, generated-code policy, and canonical commands.
Do not assume Flutter when the manifest describes a Dart-only package.
