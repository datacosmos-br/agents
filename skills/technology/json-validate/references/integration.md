# Configuração e integração

Leia esta referência ao selecionar draft e opções ou integrar subschemas, UMD e tipos.

## Escolher o draft

Defina o draft explicitamente quando o schema exigir uma versão específica:

```typescript
const validator = ZSchema.create({ version: "draft-07" });
```

Valores aceitos: `'draft-04'`, `'draft-06'`, `'draft-07'`, `'draft2019-09'`,
`'draft2020-12'` (padrão), `'none'`.

Consulte a [comparação entre drafts](draft-comparison.md) quando selecionar recursos
ou planejar uma migração.

## Opções comuns

| Opção                  | Padrão  | Finalidade                                                                    |
| ---------------------- | ------- | ----------------------------------------------------------------------------- |
| `breakOnFirstError`    | `false` | Interromper a validação no primeiro erro                                      |
| `noEmptyStrings`       | `false` | Rejeitar strings vazias do tipo `string`                                      |
| `noEmptyArrays`        | `false` | Rejeitar arrays vazios do tipo `array`                                        |
| `strictMode`           | `false` | Ativar todas as verificações estritas                                         |
| `ignoreUnknownFormats` | `false` | Suprimir erros de formato desconhecido (drafts modernos sempre ignoram)       |
| `formatAssertions`     | `null`  | `null`=sempre validar, `true`=respeitar vocabulário, `false`=somente anotação |
| `reportPathAsArray`    | `false` | Relatar caminhos como arrays em vez de strings JSON Pointer                   |

Consulte [todas as opções](options.md) para tipos, padrões e comportamento completo.

## Validar subschemas

Selecione um caminho específico dentro do schema:

```typescript
validator.validate(carData, fullSchema, { schemaPath: "definitions.car" });
```

## Usar no navegador com UMD

```html
<script src="node_modules/z-schema/umd/ZSchema.min.js"></script>
<script>
  var validator = ZSchema.create();
  try {
    validator.validate({ name: "test" }, { type: "object" });
  } catch (err) {
    console.log(err.details);
  }
</script>
```

## Importar tipos TypeScript

Importe os tipos exportados pelo pacote com `import type` e os valores com `import`:

```typescript
import type {
  JsonSchema, // Schema type (all drafts union)
  ZSchemaOptions, // Configuration options
  ValidateOptions, // Per-call options (schemaPath, includeErrors, excludeErrors)
  ValidateResponse, // { valid: boolean, err?: ValidateError }
  SchemaErrorDetail, // Individual error detail
  ErrorCode, // Error code string literal type
  FormatValidatorFn, // (input: unknown) => boolean | Promise<boolean>
  SchemaReader, // (uri: string) => JsonSchema
} from "z-schema";

import { ValidateError } from "z-schema";
```
