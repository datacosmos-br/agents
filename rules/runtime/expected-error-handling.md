---
description: Erros conhecidos ou esperados são tratados no serviço ou CLI, com severidade declarada, sem silenciamento e sem abortar o programa; só a falha grave aborta.
capsule_summary: |
  Erros conhecidos ou esperados são tratados no serviço ou CLI dono, nunca engolidos.
  A emissão usa `u.Cli.logging`: TRACE = DEBUG + stack; DEBUG na entrada de todo
  handler e nos componentes globais de diagnóstico; INFO normal; WARNING sem impacto;
  ERROR recuperado por regra; FATAL aborta. A API propaga o resultado tipado; a
  severidade e o tratamento pertencem ao local de uso. Só corrupção, invariante
  violada, estado inseguro ou falha não classificada sem resultado declarado aborta.
metadata:
  aihub.tags: '["decision:ADR-0043","effective:2026-12-07","route:both"]'
---

# Erros conhecidos e esperados

Toda condição conhecida ou esperada — entrada inválida, arquivo opcional ausente,
condição de host declarada, resposta remota já prevista — é classificada e tratada pelo
serviço ou CLI dono. O processo continua e só a capacidade afetada degrada; o programa
não aborta por uma condição esperada.

A emissão passa por `u.Cli.logging`, com um vocabulário único:

- `TRACE`: tudo de `DEBUG` mais o stack trace; toda exceção registrada em qualquer
  nível carrega o stack.
- `DEBUG`: entrada de todo handler e informação importante de diagnóstico;
  componentes globais de apoio (HTTP, subprocesso, CLI, hooks) registram
  automaticamente na entrada.
- `INFO`: chamadas normais e informativas.
- `WARNING`: algo errado sem impacto no funcionamento; o trabalho continua.
- `ERROR`: falha recuperada por uma regra; o resultado declara o que não foi feito.
- `FATAL`: processo abortado. Reservado a falha grave: corrupção ou perda de dados,
  invariante violada, estado inseguro, ou falha não classificada sem resultado declarado.

O tratamento é sempre do serviço ou da CLI. A API apenas propaga o resultado tipado ao
chamador; ela não captura, não escolhe severidade e não decide o que fazer — isso depende
do local de uso. Silenciamento é proibido: a causa permanece tipada e observável no
resultado ou no log, e um fallback que apaga a causa é defeito no dono
([lei](../law.md) 8). O teste de contrato cobre o caminho esperado, prova que o processo
continua e que a severidade e a causa foram emitidas.
