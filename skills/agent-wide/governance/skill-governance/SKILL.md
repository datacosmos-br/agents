---
name: skill-governance
description: "autoria de skill, governança de bundle, avaliação semântica"
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
  version: 2.1.0
---

# Governança de skills

Ative ao criar, mudar, classificar, avaliar ou remover um bundle de skill. Leia o
`complete procedure` (arquivo da skill), busque primeiro no catálogo ativo, e crie uma
identidade nova só para uma capacidade recorrente distinta. Não use este workflow para
comandos, agentes ou regras.

Modele especialização como um DAG explícito `extends:<skill>`. Carregue ancestrais do mais
amplo ao mais estreito; cada filho referencia `$<parent>` e é dono só do seu delta. Nunca
copie detalhe de linguagem, framework, biblioteca ou projeto para uma skill mais ampla.
