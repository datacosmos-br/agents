---
name: agents-refactor
description: "Refatora AGENTS.md, CLAUDE.md e similares inflados com divulgação progressiva e sem contradições. Use quando um arquivo de instrução de agente estiver grande, duplicado ou contraditório."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-09-07","usage:on-demand"]'
---

# Refatoração de MD de Agente

Refatore arquivos de instrução de agente inflados (AGENTS.md, CLAUDE.md, COPILOT.md etc.) para
seguir os **princípios de divulgação progressiva** - mantendo o essencial na raiz e organizando
o restante em arquivos vinculados e categorizados.

---

## Proveniência

- Origem: <https://github.com/softaworks/agent-toolkit> (`agent-md-refactor`)
- Commit: `3027f20f3181758385a1bb8c022d4041dfb4de84`
- Licença: MIT

## Gatilhos

Use esta skill quando:

- "refatore meu AGENTS.md" / "refatore meu CLAUDE.md"
- "divida minhas instruções de agente"
- "organize meu arquivo CLAUDE.md"
- "meu AGENTS.md está longo demais"
- "divulgação progressiva para minhas instruções"
- "limpe minha configuração de agente"

---

## Referência Rápida

| Fase          | Ação                          | Saída                                   |
| ------------- | ----------------------------- | --------------------------------------- |
| 1. Analisar   | Encontrar contradições        | Lista de conflitos a resolver           |
| 2. Extrair    | Identificar o essencial       | Instruções centrais para o arquivo raiz |
| 3. Categorizar| Agrupar as demais instruções  | Categorias lógicas                      |
| 4. Estruturar | Criar a hierarquia de arquivos| Raiz + arquivos vinculados              |
| 5. Podar      | Sinalizar para exclusão       | Instruções redundantes/vagas            |

---

## Processo

### Fase 1: Encontrar Contradições

Identifique quaisquer instruções que entrem em conflito entre si.

**Procure por:**

- Diretrizes de estilo contraditórias (ex.: "use ponto e vírgula" vs "não use ponto e vírgula")
- Instruções de workflow conflitantes
- Preferências de ferramenta incompatíveis
- Padrões mutuamente exclusivos

**Para cada contradição encontrada:**

```markdown
## Contradição encontrada

**Instrução A:** [citação] **Instrução B:** [citação]

**Pergunta:** Qual deve ter precedência, ou ambas devem ser condicionais?
```

Peça ao usuário para resolver antes de prosseguir.

---

### Fase 2: Identificar o Essencial

Extraia APENAS o que pertence ao arquivo raiz do agente. A raiz deve ser mínima -
informações que se aplicam a **toda e qualquer tarefa**.

**Conteúdo essencial (manter na raiz):**

| Categoria              | Exemplo                                              |
| ---------------------- | ---------------------------------------------------- |
| Descrição do projeto   | Uma frase: "Um dashboard React para analytics"       |
| Gerenciador de pacotes | Apenas se não for npm (ex.: "Usa pnpm")              |
| Comandos não padrão    | Comandos personalizados de build/test/typecheck      |
| Substituições críticas | Coisas que DEVEM substituir os padrões               |
| Regras universais      | Aplicam-se a 100% das tarefas                        |

**NÃO essencial (mover para arquivos vinculados):**

- Convenções específicas de linguagem
- Diretrizes de teste
- Detalhes de estilo de código
- Padrões de framework
- Padrões de documentação
- Detalhes de workflow de git

---

### Fase 3: Agrupar o Restante

Organize as instruções restantes em categorias lógicas.

**Categorias comuns:**

| Categoria         | Conteúdo                                                  |
| ----------------- | --------------------------------------------------------- |
| `typescript.md`   | Convenções de TS, padrões de tipos, regras de strict mode |
| `testing.md`      | Frameworks de teste, cobertura, padrões de mock           |
| `code-style.md`   | Formatação, nomenclatura, comentários, estrutura          |
| `git-workflow.md` | Commits, branches, PRs, revisões                          |
| `architecture.md` | Padrões, estrutura de pastas, dependências                |
| `api-design.md`   | Convenções REST/GraphQL, tratamento de erros              |
| `security.md`     | Padrões de autenticação, validação de entrada, segredos   |
| `performance.md`  | Regras de otimização, cache, lazy loading                 |

**Regras de agrupamento:**

1. Cada arquivo deve ser autocontido em seu tópico
2. Busque de 3 a 8 arquivos (nem muito granular, nem muito amplo)
3. Nomeie os arquivos claramente: `{topic}.md`
4. Inclua apenas instruções acionáveis

---

### Fase 4: Criar a Estrutura de Arquivos

**Estrutura de saída:**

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

**Template do arquivo raiz:**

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

**Template de cada arquivo vinculado:**

```markdown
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

\`\`\`typescript // Exemplo do padrão correto \`\`\`

### Evite

\`\`\`typescript // Exemplo do que não fazer \`\`\`
```

---

### Fase 5: Sinalizar para Exclusão

Identifique instruções que devem ser removidas por completo.

**Exclua se:**

| Critério             | Exemplo                                 | Por que excluir     |
| -------------------- | --------------------------------------- | ------------------- |
| Redundante           | "Use TypeScript" (em um projeto .ts)    | O agente já sabe    |
| Vago demais          | "Escreva código limpo"                  | Não é acionável     |
| Óbvio demais         | "Não introduza bugs"                    | Desperdiça contexto |
| Comportamento padrão | "Use nomes de variáveis descritivos"    | Prática padrão      |
| Desatualizado        | Referencia APIs obsoletas               | Não se aplica mais  |

**Formato de saída:**

```markdown
## Sinalizado para exclusão

| Instrução                         | Motivo                              |
| --------------------------------- | ----------------------------------- |
| "Escreva código limpo e mantenível" | Vago demais para ser acionável     |
| "Use TypeScript"                  | Redundante - o projeto já é TS      |
| "Não commite segredos"            | O agente já sabe disso              |
| "Siga as boas práticas"           | Sem sentido sem especificidade      |
```

---

## Checklist de Execução

```text
[ ] Fase 1: todas as contradições identificadas e resolvidas
[ ] Fase 2: o arquivo raiz contém APENAS o essencial
[ ] Fase 3: todas as instruções restantes categorizadas
[ ] Fase 4: estrutura de arquivos criada com links corretos
[ ] Fase 5: instruções redundantes/vagas removidas
[ ] Verifique: cada arquivo vinculado é autocontido
[ ] Verifique: o arquivo raiz tem menos de 50 linhas
[ ] Verifique: todos os links funcionam
```

---

## Anti-Padrões

| Evite                       | Por quê                      | Em vez disso                        |
| --------------------------- | ---------------------------- | ----------------------------------- |
| Manter tudo na raiz         | Inflado, difícil de manter   | Divida em arquivos vinculados       |
| Categorias demais           | Fragmentação                 | Consolide tópicos relacionados      |
| Instruções vagas            | Desperdiça tokens, sem valor | Seja específico ou exclua           |
| Duplicar padrões            | O agente já sabe             | Substitua apenas quando necessário  |
| Aninhamento profundo        | Difícil de navegar           | Estrutura plana com links           |

---

## Exemplos

### Antes (Raiz Inflada)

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

### Depois (Divulgação Progressiva)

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

---

## Verificação

Após refatorar, verifique:

1. **O arquivo raiz é mínimo** - Menos de 50 linhas, apenas informações universais
2. **Os links funcionam** - Todos os arquivos referenciados existem
3. **Sem contradições** - As instruções são consistentes
4. **Conteúdo acionável** - Toda instrução é específica
5. **Cobertura completa** - Nenhuma instrução foi perdida (a menos que sinalizada para exclusão)
6. **Arquivos autocontidos** - Cada arquivo vinculado é independente

---
