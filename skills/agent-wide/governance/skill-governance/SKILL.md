---
name: skill-governance
description: "Governa criação, mudança, classificação, avaliação e remoção de bundles de skill do catálogo. USE FOR: criar, editar, renomear, avaliar ou apagar uma skill ou sua suíte de evals. DO NOT USE FOR: comandos, agentes ou regras."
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

Uma mudança de skill é aceita só depois de medida: cada caso da suíte roda com a skill e
sem ela (ou contra a versão anterior), um comparador cego que não conhece a origem julga
as duas saídas, e vence só a versão cujas asserções se verificam na transcrição. Asserção
que passa nos dois braços não discrimina e é reescrita.
