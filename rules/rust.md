---
globs: ["*.rs", "**/*.rs", "Cargo.toml"]
description: Fatos de Rust que seu compilador e linters não impõem
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0017] Rust

A toolchain declarada e o workspace Cargo do projeto são donos de builds, features e
dependências; nenhuma arquitetura de outro repositório é imposta. Falha viaja como
`Result` através de `?` e nunca é descartada; `unwrap` e `expect` aparecem só em testes
ou atrás de um invariante que o projeto documenta. Lifetimes são escritos só onde o
compilador precisa deles ou eles esclarecem um contrato público. APIs públicas
documentam seu contrato, e todo bloco `unsafe` declara seu invariante local e passa pela
revisão de segurança do repositório. O resto é a [lei](law.md).
