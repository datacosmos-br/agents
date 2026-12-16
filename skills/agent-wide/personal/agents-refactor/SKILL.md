---
name: agents-refactor
description: "Refatora AGENTS.md, CLAUDE.md e similares inflados com divulgação progressiva e sem contradições. USE FOR: arquivo de instrução de agente estiver grande, duplicado ou contraditório."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-09-07","usage:on-demand"]'
---

# Refatoração de MD de Agente

Refatore arquivos de instrução de agente inflados (AGENTS.md, CLAUDE.md, COPILOT.md
etc.) para seguir os **princípios de divulgação progressiva** - mantendo o essencial na
raiz e organizando o restante em arquivos vinculados e categorizados.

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

## Fronteira com projeções geradas

Uma projeção instalada (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) pertence ao gerador que a declara.
Em projetos FLEXT/ai-hub, refatore a fonte canônica no repositório de governança e regenere quando
o arquivo prova propriedade gerenciada (marcador de geração ou declaração do dono); nunca edite a
cópia instalada. A ausência de marcador **não** prova que o arquivo seja autorável: confirme com o
dono e com o estado atual do projeto antes de aplicar esta skill diretamente — um `CLAUDE.md` sem
marcador pode ser só um ponteiro para `@AGENTS.md`, e `AGENTS.md` e o código pertencem ao projeto
a que pertencem.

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

Quando o alvo é um catálogo governado, não um arquivo de projeto comum, leia antes a lane
do repositório: um checkout em `wip/<outro-bead>` pertence a outra sessão. Refatore o dono
canônico - o fonte; uma projeção instalada só muda pelo seu gerador.

### Fase 1: Encontrar Contradições

Identifique quaisquer instruções que entrem em conflito entre si.

**Procure por:**

- Diretrizes de estilo contraditórias (ex.: "use ponto e vírgula" vs "não use ponto e
  vírgula")
- Instruções de workflow conflitantes
- Preferências de ferramenta incompatíveis
- Padrões mutuamente exclusivos

Para cada contradição, registre as duas instruções e a pergunta de precedência no
[modelo de contradição](references/modelos-e-exemplos.md#contradição-encontrada).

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

Crie a raiz mínima e os arquivos vinculados conforme a
[estrutura de saída](references/modelos-e-exemplos.md#estrutura-de-saída).
Ao escrever cada parte, use o
[modelo de raiz](references/modelos-e-exemplos.md#arquivo-raiz) e o
[modelo de arquivo vinculado](references/modelos-e-exemplos.md#arquivo-vinculado).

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

Registre instrução e motivo no
[modelo de sinalização para exclusão](references/modelos-e-exemplos.md#sinalizado-para-exclusão).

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

Compare a [raiz inflada](references/modelos-e-exemplos.md#antes-raiz-inflada) com o
[resultado da divulgação progressiva](references/modelos-e-exemplos.md#depois-divulgação-progressiva)
ao decidir o que permanece na raiz.

---

## Verificação

Após refatorar, verifique:

1. **O arquivo raiz é mínimo** - Menos de 50 linhas, apenas informações universais
2. **Os links funcionam** - Todos os arquivos referenciados existem
3. **Sem contradições** - As instruções são consistentes
4. **Conteúdo acionável** - Toda instrução é específica
5. **Cobertura completa** - Nenhuma instrução foi perdida (a menos que sinalizada para
   exclusão)
6. **Arquivos autocontidos** - Cada arquivo vinculado é independente

---
