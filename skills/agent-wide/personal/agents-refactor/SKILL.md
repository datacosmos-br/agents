---
name: agents-refactor
description: "Refatora AGENTS.md, regras, docs e ADRs inflados com divulgação progressiva e sem contradições. USE FOR: artefato de instrução ou governança estiver grande, duplicado ou contraditório. DO NOT USE FOR: código-fonte, configuração de build ou runtime, ou artefato já mínimo."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-09-07","usage:on-demand"]'
---

# [S0013] Refatoração de artefatos de governança

Refatore artefatos de instrução e governança inflados (AGENTS.md, CLAUDE.md, regras,
runbooks e ADRs) para seguir os **princípios de divulgação progressiva** - mantendo o
essencial na raiz e organizando o restante em arquivos vinculados e categorizados.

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
- "esta regra está inflada, duplicada ou contraditória"
- "este runbook ou doc de governança está inflado"
- "este ADR repete o corpo normativo de outra fonte"

## Fronteira com projeções geradas

Uma projeção instalada (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) pertence ao gerador que a
declara. Em projetos FLEXT/ai-hub, refatore a fonte canônica no repositório de
governança e regenere quando o arquivo prova propriedade gerenciada (marcador de geração
ou declaração do dono); nunca edite a cópia instalada. A ausência de marcador **não**
prova que o arquivo seja autorável: confirme com o dono e com o estado atual do projeto
antes de aplicar esta skill diretamente — um `CLAUDE.md` sem marcador pode ser só um
ponteiro para `@AGENTS.md`, e `AGENTS.md` e o código pertencem ao projeto a que
pertencem.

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

## Tipos de artefato e o mínimo de cada um

Vale para regra, doc/runbook, ADR e AGENTS.md. Cada tipo guarda só o seu mínimo; o que
não muda uma decisão do leitor sai ou vira ponteiro.

| Tipo        | O mínimo que fica                                                                                                                                          |
| ----------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Regra       | Código, escopo, gatilho, quem age, obrigação ou proibição, condição de parada e evidência de cumprimento. Exceção só se existir, com autoridade explícita. |
| Doc/runbook | Objetivo, público, pré-condições, passos, como conferir, como parar e fonte vigente. Cite a regra pelo código e seção, sem reescrevê-la.                   |
| ADR         | Código, status, contexto, decisão, alternativas e consequências. Preserve o histórico: decisão mudada vincula a sucessora, não reescreve a antiga.         |
| AGENTS.md   | Entrada curta: escopo, primeiros passos, como localizar regras, ferramentas do dono e bloqueios à vista. Aponte para os donos; não replique o manual.      |

## Códigos e referências

Todo artefato do catálogo de governança declara seu código: regra, skill e comando no
título (R/S/C); ADR pelo próprio número (`ADR-####`, indexado como `A####`). Doc/runbook
e AGENTS.md de projeto referenciam esses códigos e não recebem código próprio.
Referencie outro artefato pelo código com a seção (ex.: `S0013 §Processo`), nunca
copiando o texto dele; duplicação é violação. O índice `docs/codes-index.md`, gerado por
`python -m agents_governance codes apply`, é a correlação código → caminho: código sem
entrada, entrada para dois artefatos ou renumerar alias sem decisão e mapa é defeito.

## Prova de aceitação

1. Cobertura: para cada regra, mostre trecho de origem → seção final → comportamento
   preservado (escopo, comando, limite, permissão, bloqueio, evidência, exceção).
2. Navegação: alguém sem contexto sai do AGENTS.md, acha a regra, identifica o dono e
   sabe o próximo passo sem ler cópias.
3. Regressão: aplique a uma regra repetida com escopos distintos, um ADR superado, um
   AGENTS.md que contraria o dono, um código ausente/duplicado/movido, um link privado
   indevido e uma simplificação que perdeu confirmação ou mudou limite.
4. Reaplicação: rodar de novo no mesmo conteúdo não cria duplicata, código extra nem
   mudança semântica.

## Processo

Quando o alvo é um catálogo governado, não um arquivo de projeto comum, leia antes a
lane do repositório: um checkout em `wip/<outro-bead>` pertence a outra sessão. Refatore
o dono canônico - o fonte; uma projeção instalada só muda pelo seu gerador.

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

## Carga de contexto e ponteiros

Todo arquivo ou ponteiro gasta um de dois orçamentos: a **carga de contexto** (o que
fica sempre na janela do agente) ou a **carga cognitiva** (o humano precisa saber que o
documento existe). Material alcançado só por ponteiro foge da primeira ao preço da linha
do ponteiro; material sem ponteiro depende só da segunda.

- **O ponteiro decide o gatilho.** Uma linha da raiz que nomeia um documento diz o que
  ele é e quais ramos, casos distintos que o documento trata, levam a abri-lo. A
  redação, não o alvo, define se e quando o agente chega lá. Material obrigatório atrás
  de ponteiro fraco é bug de variância: afie a redação primeiro e embuta o conteúdo só
  se isso falhar.
- **Um gatilho por ramo.** Sinônimos que renomeiam o mesmo ramo se fundem; a palavra que
  dispara vem primeiro e identidade que o corpo já carrega sai.
- **Embuta o que todo ramo precisa; empurre para trás de ponteiro o que só alguns ramos
  alcançam.** Referência que deveria estar disclosed e fica no meio dos passos enterra
  os passos.
- **Cache só o que o ambiente não responde.** Comando, script e estrutura de pastas já
  são fonte de verdade em `package.json`, config e `--help`; a instrução guarda a
  convenção não escrita, o motivo de uma escolha e a armadilha que nenhuma config
  confessa.
- **Cada passo termina em critério de conclusão** verificável e exaustivo; critério vago
  convida a encerrar cedo.
- **Prefira o alvo positivo à proibição.** A poda inclui a frase que o modelo já obedece
  por padrão: apague a frase inteira em vez de aparar palavras.
- **Camada que só se acumula é sedimento**: remover parece arriscado e acrescentar
  parece seguro; a poda corta até a camada que ainda vive.

---

## Checklist de Execução

```text
[ ] Fase 1: todas as contradições identificadas e resolvidas
[ ] Fase 2: o arquivo raiz contém APENAS o essencial
[ ] Fase 3: todas as instruções restantes categorizadas
[ ] Fase 4: estrutura de arquivos criada com links corretos
[ ] Fase 5: instruções redundantes/vagas removidas
[ ] Ponteiros: cada ponteiro da raiz mapeia a um único ramo e nomeia seu gatilho; nenhum comando ou estrutura de pastas copiado de package.json/config
[ ] Códigos: cada artefato declara o seu; referências só por código e seção
[ ] Cobertura e reaplicação provadas (Prova de aceitação)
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
