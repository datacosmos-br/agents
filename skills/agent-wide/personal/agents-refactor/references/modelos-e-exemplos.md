# Modelos e exemplos de refatoração

## Sumário

- [Contradição encontrada](#contradição-encontrada)
- [Estrutura de saída](#estrutura-de-saída)
- [Arquivo raiz](#arquivo-raiz)
- [Arquivo vinculado](#arquivo-vinculado)
- [Sinalizado para exclusão](#sinalizado-para-exclusão)
- [Antes: raiz inflada](#antes-raiz-inflada)
- [Depois: divulgação progressiva](#depois-divulgação-progressiva)

## Contradição encontrada

```markdown
## Contradição encontrada

**Instrução A:** [citação] **Instrução B:** [citação]

**Pergunta:** Qual deve ter precedência, ou ambas devem ser condicionais?
```

## Estrutura de saída

Escolha um diretório de instruções para o projeto. Os modelos abaixo usam `.claude/`.
Se o projeto adotar `docs/agent-instructions/`, substitua o prefixo `.claude/` por
`docs/agent-instructions/` em todos os links da raiz e dos exemplos antes de copiar
os arquivos. Crie os arquivos no diretório escolhido e confira os links resultantes.

```text
project-root/
├── CLAUDE.md (or AGENTS.md)     # Raiz mínima com links
└── .claude/                      # Or docs/agent-instructions/
    ├── typescript.md
    ├── testing.md
    ├── code-style.md
    ├── git-workflow.md
    └── architecture.md
```

## Arquivo raiz

```markdown
# Nome do projeto

Descrição do projeto em uma frase.

## Referência rápida

- **Package Manager:** pnpm
- **Build:** `pnpm build`
- **Test:** `pnpm test`
- **Typecheck:** `pnpm typecheck`

## Instruções detalhadas

Para diretrizes específicas, veja:

- [TypeScript Conventions](.claude/typescript.md)
- [Testing Guidelines](.claude/testing.md)
- [Code Style](.claude/code-style.md)
- [Git Workflow](.claude/git-workflow.md)
- [Architecture Patterns](.claude/architecture.md)
```

## Arquivo vinculado

````markdown
# Diretrizes de {Tópico}

## Visão geral

Contexto breve de quando estas diretrizes se aplicam.

## Regras

### Categoria de regra 1

- Specific, actionable instruction
- Another specific instruction

### Categoria de regra 2

- Instrução específica e acionável

## Exemplos

### Bom

```typescript
// Exemplo do padrão correto
```

### Evite

```typescript
// Exemplo do que não fazer
```
````

## Sinalizado para exclusão

```markdown
## Sinalizado para exclusão

| Instrução                         | Motivo                              |
| --------------------------------- | ----------------------------------- |
| "Escreva código limpo e mantenível" | Vago demais para ser acionável     |
| "Use TypeScript"                  | Redundante - o projeto já é TS      |
| "Não commite segredos"            | O agente já sabe disso              |
| "Siga as boas práticas"           | Sem sentido sem especificidade      |
```

## Antes: raiz inflada

```markdown
# CLAUDE.md

Este é um projeto React.

## Estilo de código

- Use 2 espaços
- Use ponto e vírgula
- Prefira const a let
- Use arrow functions ... (mais 200 linhas)

## Testes

- Use Jest
- Cobertura > 80% ... (mais 100 linhas)

## TypeScript

- Habilite strict mode ... (mais 150 linhas)
```

## Depois: divulgação progressiva

```markdown
# CLAUDE.md

Dashboard React para visualização de analytics em tempo real.

## Comandos

- `pnpm dev` - Inicia o servidor de desenvolvimento
- `pnpm test` - Roda testes com cobertura
- `pnpm build` - Build de produção

## Diretrizes

- [Estilo de código](.claude/code-style.md)
- [Testes](.claude/testing.md)
- [TypeScript](.claude/typescript.md)
```
