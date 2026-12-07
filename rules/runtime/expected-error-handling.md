---
description: Erros conhecidos ou esperados são tratados no serviço ou CLI, com severidade declarada, sem silenciamento e sem abortar o programa; só a falha grave aborta.
capsule_summary: |
  Erros conhecidos ou esperados são tratados no serviço ou CLI dono, nunca engolidos:
  WARNING é aviso sem impacto; ERROR é falha recuperada por regra; FATAL é processo
  abortado. A emissão usa o sink da CLI (`u.Cli`). A API apenas propaga o resultado
  tipado; a severidade e o tratamento pertencem ao local de uso. Só corrupção,
  invariante violada, estado inseguro ou falha não classificada sem resultado declarado
  aborta.
metadata:
  aihub.tags: '["decision:ADR-0043","effective:2026-12-07","route:both"]'
---

# Erros conhecidos e esperados

Toda condição conhecida ou esperada — entrada inválida, arquivo opcional ausente,
condição de host declarada, resposta remota já prevista — é classificada e tratada pelo
serviço ou CLI dono. O processo continua e só a capacidade afetada degrada; o programa
não aborta por uma condição esperada.

A emissão usa o sink da CLI (`u.Cli.logging`), com um vocabulário único:

- `WARNING`: algo errado sem impacto no funcionamento; o trabalho continua. Usa
  `u.Cli.warning`.
- `ERROR`: falha recuperada por uma regra; o resultado declara o que não foi feito. Usa
  `u.Cli.error`.
- `FATAL`: processo abortado. Reservado a falha grave: corrupção ou perda de dados,
  invariante violada, estado inseguro, ou falha não classificada sem resultado declarado.
  Emite pelo mesmo sink (`u.Cli.error` com detalhe) imediatamente antes do aborto tipado.

Um logger paralelo, `print` ou escrita direta em `sys.stderr` é defeito no dono. Se a
ferramenta nativa passar a expor uma entrada dedicada `u.Cli.logging`, ela é a única
usada; a capacidade nunca é reimplementada no projeto consumidor.

O tratamento é sempre do serviço ou da CLI. A API apenas propaga o resultado tipado ao
chamador; ela não captura, não escolhe severidade e não decide o que fazer — isso depende
do local de uso. Silenciamento é proibido: a causa permanece tipada e observável no
resultado ou no log, e um fallback que apaga a causa é defeito no dono
([lei](../law.md) 8). O teste de contrato cobre o caminho esperado, prova que o processo
continua e que a severidade e a causa foram emitidas.
