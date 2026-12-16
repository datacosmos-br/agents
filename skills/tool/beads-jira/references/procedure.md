# Procedimento de conciliação Beads ↔ Jira ↔ Notion ↔ Docs ↔ Código

Alinhamento direto por MCP, com revisão. Nenhuma configuração `jira.*` no bd e nenhum
`bd jira sync` (rota exterminada pelo operador em 2026-12-14).

## 1. Localizar tudo sobre o item

- **Bead**: `gc bd show <id>`, dependências (`gc bd dep list <id>`), relacionadas
  (`gc bd search <termo>`), histórico de fechamento.
- **Jira (MCP)**: `searchJiraIssuesUsingJql` com
  `summary ~ "<tema>" OR text ~ "<bead-id>"` (restrinja ao projeto quando conhecido);
  `getJiraIssue` para o detalhe e os comentários.
- **Notion (MCP)**: `notion-search` com o nome do tema/projeto; `notion-fetch` na página
  canônica; nunca crie página nova antes de procurar a existente.
- **Código/PRs**: `rg -n "<termo>"`, `gh pr list --search "<termo>"`,
  `git log --grep "<bead>"`, `git log -S "<símbolo>"`.
- **OpenViking**: `openviking_find`/`search` quando a memória do assunto estiver no caminho.

## 2. Matriz de correlação

Monte `Bead ↔ Jira ↔ Notion ↔ arquivos/PRs ↔ dono`, com fonte e confiança por linha.
Exemplo real (2026-12-14): `gc-6ypns` ↔ `COSM206-794` (espelho do épico) e
`COSM206-767` (processo de conciliação) ↔ Notion
`43659752d886811896c9da09b12deccf` (índice) ↔ PRs `gascity#70/#71/#73/#78`.

## 3. Desduplicar antes de criar

- Mesmo tema em vários lugares? escolha UM canônico; os demais viram link ou são
  fechados como `superseded por <canônico>`.
- Defeito que já tem bead/dono? anexe evidência à existente; não crie paralela.
- Página Notion do mesmo tema? atualize a canônica e relacione; não copie o conteúdo.
- Issue Jira já existente? correlacione pelo id/tema (nunca pelo título sozinho).

## 4. Aplicar atualizações (revisadas)

- **Beads**: `gc bd update <id> --append-notes "comando; cwd; exit; saída decisiva"`;
  feche somente com `gc bd close <id> --reason "DONE: comando; cwd; exit; saída decisiva; commit SHA"` (ou `SUPERSEDED:`/`OBSOLETE:`), após verificar filhos e lanes ativos.
- **Jira**: comentário com a correlação e links (o MCP escreve). Só transicione ou
  altere campos de um ticket quando o dono autorizou **por item**.
- **Notion**: atualize a página canônica (índice/matriz/estado); marque satélites como
  consolidadas apontando para ela.
- **Docs/código**: PR no mesmo ciclo (ADR/guia + código + testes), com a referência Jira
  no corpo do PR quando aplicável.

## 5. Verificar por leitura de volta

Releia cada sistema (`getJiraIssue`, `notion-fetch`, `gc bd show`) e confirme o conteúdo
publicado; registre os ids gerados (ex.: `commentId`).

## 6. Recuperação

Se uma correlação estiver errada: corrija no lugar com comentário nomeando o mapeamento
antigo→novo e a fonte. Nunca apague histórico, comentário ou evidência. Se faltar
credencial, peça o passo humano UMA vez - e nunca configure `jira.*` no bd.
