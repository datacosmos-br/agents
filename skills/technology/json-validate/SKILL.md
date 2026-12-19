---
name: json-validate
description: "Valida payloads JSON contra JSON Schema com z-schema e relata violações. USE FOR: precisar validar JSON contra um schema."
license: MIT
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0038","detect:dependency:npm:z-schema","effective:2026-09-07","route:project","subject:schema","usage:on-demand"]'
---

# [S0112] Validar dados JSON com z-schema

Valide payloads com JSON Schema draft-04, draft-06, draft-07, draft-2019-09 ou
draft-2020-12. O padrão do z-schema é `draft2020-12`.

## Início rápido

Instale a dependência com `npm install z-schema`.

```typescript
import ZSchema from "z-schema";

const validator = ZSchema.create();

const schema = {
  type: "object",
  properties: {
    name: { type: "string" },
    age: { type: "integer", minimum: 0 },
  },
  required: ["name"],
};

// Throws on invalid data
validator.validate({ name: "Alice", age: 30 }, schema);
```

## Escolher o modo

Combine `async` e `safe` conforme o contrato da operação.

| Modo                   | Criação                                       | Retorno                     | Aplicação                                     |
| ---------------------- | --------------------------------------------- | --------------------------- | --------------------------------------------- |
| Síncrono com exceção   | `ZSchema.create()`                            | `true` ou `ValidateError`   | Scripts e middleware sem formatos assíncronos |
| Síncrono seguro        | `ZSchema.create({ safe: true })`              | `{ valid, err? }`           | Inspecionar falhas sem try/catch              |
| Assíncrono com exceção | `ZSchema.create({ async: true })`             | `Promise<true>` ou rejeição | Usar validadores de formato assíncronos       |
| Assíncrono seguro      | `ZSchema.create({ async: true, safe: true })` | `Promise<{ valid, err? }>`  | Combinar async e resultado sem exceção        |

Consulte [modos e erros](references/validation-modes.md) para os exemplos completos
dos quatro modos e para usar `validateSafe()` em um validador comum.

## Fluxo

1. Escolha o draft exigido pelo schema; declare `version` quando diferir do padrão.
2. Crie a variante com `ZSchema.create(options?)`. Não use `new ZSchema()`.
3. Compile schemas reutilizados com `validateSchema()` e registre as referências
   necessárias antes de validar os dados.
4. Registre formatos no escopo global, na instância ou nas opções. Para formatos que
   retornam `Promise<boolean>`, selecione `async: true`.
5. Execute `validate()` ou `validateSafe()`. Passe `ValidateOptions` no terceiro
   argumento para selecionar `schemaPath`, `includeErrors` ou `excludeErrors`.
6. Leia os erros em `.details`, não em `.errors`. Percorra `inner` quando houver
   erros aninhados de `anyOf`, `oneOf` ou `not`.

## Leitura sob demanda

| Necessidade                                                                                   | Referência                                                                                                                                                                     |
| --------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| Escolher throw/safe, sync/async, filtrar ou percorrer erros                                   | [Modos e erros](references/validation-modes.md)                                                                                                                                |
| Pré-compilar schemas, registrar `$ref`, carregar schemas ou diagnosticar referências ausentes | [Schemas e formatos](references/schemas-and-formats.md)                                                                                                                        |
| Registrar formatos globais, por instância, nas opções ou assíncronos; listar formatos         | [Schemas e formatos](references/schemas-and-formats.md)                                                                                                                        |
| Selecionar draft, consultar opções comuns, validar subschemas, usar UMD ou importar tipos     | [Configuração e integração](references/integration.md)                                                                                                                         |
| Consultar todos os tipos, padrões e efeitos das opções                                        | [Opções](references/options.md)                                                                                                                                                |
| Comparar recursos e migrações de draft                                                        | [Comparação de drafts](references/draft-comparison.md)                                                                                                                         |
| Interpretar códigos específicos de erro                                                       | [Parte 1](references/error-codes-part1.md), [parte 2](references/error-codes-part2.md), [parte 3](references/error-codes-part3.md), [parte 4](references/error-codes-part4.md) |

## Proveniência

- Origem: <https://github.com/zaggino/z-schema> (`validating-json-data`).
- Commit: `221f6d9d15a7adc117c2872ea657ab3a6c0aeedf`.
- Licença: MIT.
