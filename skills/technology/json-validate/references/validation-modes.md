# Modos de validação e erros

Leia esta referência para implementar o modo escolhido ou interpretar falhas.
Os exemplos usam os dados e o schema da operação em andamento.

## Conteúdo

- [Sync throw](#sync-throw)
- [Sync safe](#sync-safe)
- [Async throw](#async-throw)
- [Async safe](#async-safe)
- [Inspecionar erros](#inspecionar-erros)

## Sync throw

```typescript
import ZSchema from "z-schema";

const validator = ZSchema.create();

try {
  validator.validate(data, schema);
} catch (err) {
  // err is ValidateError
  console.log(err.details); // SchemaErrorDetail[]
}
```

## Sync safe

```typescript
const validator = ZSchema.create({ safe: true });

const result = validator.validate(data, schema);
if (!result.valid) {
  console.log(result.err?.details);
}
```

Chame `.validateSafe()` em um validador que lança exceções para obter o mesmo formato de resultado:

```typescript
const validator = ZSchema.create();
const { valid, err } = validator.validateSafe(data, schema);
```

## Async throw

Use este modo quando os validadores de formato forem assíncronos.

```typescript
const validator = ZSchema.create({ async: true });

try {
  await validator.validate(data, schema);
} catch (err) {
  console.log(err.details);
}
```

## Async safe

```typescript
const validator = ZSchema.create({ async: true, safe: true });

const { valid, err } = await validator.validate(data, schema);
```

## Inspecionar erros

Leia `.details` de `ValidateError`: um array de `SchemaErrorDetail`.

```typescript
interface SchemaErrorDetail {
  message: string; // "Expected type string but found type number"
  code: string; // "INVALID_TYPE"
  params: (string | number | Array<string | number>)[];
  path: string | Array<string | number>; // "#/age" or ["age"]
  keyword?: string; // "type", "required", "minLength", etc.
  inner?: SchemaErrorDetail[]; // sub-errors from anyOf/oneOf/not
  schemaPath?: Array<string | number>;
  schemaId?: string;
}
```

### Percorrer erros aninhados

Percorra `inner` para os erros aninhados de combinadores (`anyOf`, `oneOf`, `not`):

```typescript
const { valid, err } = validator.validateSafe(data, schema);
if (!valid && err) {
  for (const detail of err.details) {
    console.log(`${detail.path}: [${detail.code}] ${detail.message}`);
    if (detail.inner) {
      for (const sub of detail.inner) {
        console.log(`  └─ ${sub.path}: [${sub.code}] ${sub.message}`);
      }
    }
  }
}
```

### Filtrar erros

Passe `ValidateOptions` como terceiro argumento para incluir ou excluir códigos específicos:

```typescript
// Only report type errors
validator.validate(data, schema, { includeErrors: ["INVALID_TYPE"] });

// Suppress string-length errors
validator.validate(data, schema, { excludeErrors: ["MIN_LENGTH", "MAX_LENGTH"] });
```

Consulte as [partes 1](error-codes-part1.md), [2](error-codes-part2.md),
[3](error-codes-part3.md) e [4](error-codes-part4.md) da lista de códigos de erro
quando precisar interpretar um código.
