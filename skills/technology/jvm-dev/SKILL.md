---
name: jvm-dev
description: "Desenvolve Java e Kotlin com Gradle ou Maven. USE FOR: mudar código ou build JVM."
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0008","detect:marker:build.gradle","detect:marker:build.gradle.kts","detect:marker:gradlew","detect:marker:pom.xml","detect:marker:settings.gradle","detect:marker:settings.gradle.kts","effective:2026-08-29","route:project","subject:jvm","supersedes:skill:jvm-development","usage:router"]'
---

# [S0113] JVM Development

Read [the procedure](references/procedure.md) for Java, Kotlin, Gradle, Maven, or mixed
JVM work.

The repository owns language levels, plugins, dependency resolution, formatting, static
analysis, frameworks, and test engines. Use its wrapper and canonical tasks; never
introduce a parallel build path or assume one JVM framework.
