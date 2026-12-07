# Schemas, referências e formatos

Leia esta referência quando houver schemas reutilizados, `$ref` ou formatos próprios.
O registro global afeta todas as instâncias; o registro por instância mantém o escopo local.

## Conteúdo

- [Compilar schemas](#compilar-schemas)
- [Referências remotas](#referências-remotas)
- [Formatos customizados](#formatos-customizados)

## Compilar schemas

Compile os schemas na inicialização para melhorar o desempenho e resolver
referências cruzadas:

```typescript
const validator = ZSchema.create();

const schemas = [
  {
    id: "address",
    type: "object",
    properties: { city: { type: "string" }, zip: { type: "string" } },
    required: ["city"],
  },
  {
    id: "person",
    type: "object",
    properties: {
      name: { type: "string" },
      home: { $ref: "address" },
    },
    required: ["name"],
  },
];

// Compile all schemas (validates them and registers references)
validator.validateSchema(schemas);

// Validate data using a compiled schema ID
validator.validate({ name: "Alice", home: { city: "Paris" } }, "person");
```

## Referências remotas

### Registrar manualmente

```typescript
ZSchema.setRemoteReference("http://example.com/schemas/address.json", addressSchema);
// or per-instance:
validator.setRemoteReference("http://example.com/schemas/person.json", personSchema);
```

### Carregar com schema reader

```typescript
import fs from "node:fs";
import path from "node:path";

ZSchema.setSchemaReader((uri) => {
  const filePath = path.resolve(__dirname, "schemas", uri + ".json");
  return JSON.parse(fs.readFileSync(filePath, "utf8"));
});
```

### Diagnosticar referências ausentes

```typescript
const { valid, err } = validator.validateSafe(data, schema);
if (!valid && err) {
  const missing = validator.getMissingReferences(err);
  const remote = validator.getMissingRemoteReferences(err);
}
```

## Formatos customizados

### Registrar globalmente

```typescript
ZSchema.registerFormat("postal-code", (value) => {
  return typeof value === "string" && /^\d{5}(-\d{4})?$/.test(value);
});
```

### Registrar por instância

```typescript
const validator = ZSchema.create();
validator.registerFormat("postal-code", (value) => {
  return typeof value === "string" && /^\d{5}(-\d{4})?$/.test(value);
});
```

### Registrar nas opções de criação

```typescript
const validator = ZSchema.create({
  customFormats: {
    "postal-code": (value) =>
      typeof value === "string" && /^\d{5}(-\d{4})?$/.test(value),
  },
});
```

### Usar formatos assíncronos

Retorne `Promise<boolean>` e crie o validador com `{ async: true }`.

```typescript
const validator = ZSchema.create({ async: true });
validator.registerFormat("user-exists", async (value) => {
  if (typeof value !== "number") return false;
  const user = await db.findUser(value);
  return user != null;
});
```

### Listar formatos registrados

```typescript
const formats = ZSchema.getRegisteredFormats();
```
