---
name: notion-ssot
description: "Uma página canônica por tema no Notion, revalidada nas fontes. USE FOR: criar, fundir, migrar ou atualizar páginas de projeto, decisão, status ou guia, corrigindo estado superado. DO NOT USE FOR: enviar e-mail, comentar no Jira ou apagar página sem fundir."
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0038","detect:opt-in:notion-ssot","effective:2026-12-17","route:agent","subject:agents","subject:mcp","usage:router"]'
---

# Notion como fonte única por tema

Delta da regra `workflow/context-record` (ciclo de contexto): com o
Notion conectado, cada tema tocado tem uma única página canônica no workspace
canônico que o operador nomear. O bead continua dono do estado de execução; o
Notion espelha para leitura humana e cita o dono de cada fato.

## Regras

1. Uma página canônica por tema. Antes de criar, busque o título e o assunto em
   todos os workspaces conectados; página existente é atualizada, nunca copiada.
2. Fonte por afirmação: arquivo do repositório na ponta, bead
   (`ai-hub wip bead --action show`), PR, issue Jira, e-mail ou página. O que não
   foi conferido é escrito como não verificado, com o motivo.
3. Revalide antes de escrever: cada afirmação, pendência e TODO é comparado com
   as fontes na ponta; estado superado é corrigido em toda página que o afirma.
   Conclusão já registrada não volta a ser pergunta.
4. Duplicata é fundida na canônica e passa a apontar para ela no topo. Nada é
   apagado sem fundir antes. A origem migrada recebe o link do destino.
5. Contradição entre fontes é registrada na canônica e levada ao dono; o Notion
   nunca substitui o bead, o plano do repositório nem o Jira do cliente.
6. Texto melhorado sem mudar o sentido; links internos apontam para a canônica.
7. Escrever no Notion é permitido; e-mail e comentário no Jira exigem OK
   explícito do operador.

Procedimento passo a passo: [procedure.md](references/procedure.md).
