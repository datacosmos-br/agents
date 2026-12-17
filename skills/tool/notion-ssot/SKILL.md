---
name: notion-ssot
description: "Uma página canônica por tema no Notion, revalidada nas fontes. USE FOR: criar, fundir, migrar ou atualizar páginas de projeto, decisão, reunião, status ou guia, corrigindo estado superado. DO NOT USE FOR: enviar e-mail, comentar no Jira ou apagar página sem fundir."
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0038","detect:opt-in:notion-ssot","effective:2026-12-17","route:agent","subject:agents","subject:mcp","usage:router"]'
---

# Notion como fonte única por tema

Delta da regra `workflow/context-record` (ciclo de contexto,
`operator-order-2026-12-17-notion-ssot`): com o Notion conectado, cada tema
tocado tem uma única página canônica na Datacosmos HQ. O bead continua dono do
estado de execução; o Notion espelha para leitura humana e cita a origem de cada
fato.

## Regras

1. Uma página canônica por tema, na Datacosmos HQ. Antes de criar, busque o
   título e o assunto em todos os workspaces conectados; a página canônica na HQ
   é atualizada, nunca copiada. Página encontrada fora da HQ (a Home HQ, por
   exemplo) não vira canônica: migra para a HQ, com a origem apontando à página
   antiga e um aviso nela com o link do destino.
2. Cada dado cita a origem com link: arquivo, doc ou ADR do repositório na ponta,
   PR, issue Jira, e-mail, Drive, reunião ou agenda. A página nunca cita bead: o
   fato que ele registra é citado pelo arquivo, doc ou PR que o prova. Fato é o
   que foi visto na fonte; inferência é marcada como tal e o que não foi
   conferido é escrito como não verificado, com o motivo.
3. Direção única: o Notion aponta para código, doc e PR; o repositório nunca
   aponta para o Notion; a bead pode apontar para a página.
4. Antes de escrever, cobrar ou pedir confirmação, revalide cada afirmação,
   pendência e TODO nesta ordem: e-mail enviado pelo operador, e-mail recebido,
   Jira, Drive, reuniões e agenda, e o repositório na ponta, PRs e beads. O que o
   operador enviou prevalece sobre o que outras pessoas escreveram; divergência
   com o repositório ou o PR segue a regra 7. Estado superado é corrigido em toda
   página que o afirma.
5. Fato encerrado nunca volta como pergunta nem como pedido de confirmação; a
   referência é a decisão registrada, com a fonte, na página canônica do tema ou
   na página de decisões que ela liga.
6. Duplicata é fundida na canônica e passa a apontar para ela no topo. Nada é
   apagado sem fundir antes.
7. Contradição entre fontes é registrada na canônica e levada ao dono; o Notion
   nunca substitui o bead, o plano do repositório nem o Jira do cliente.
8. Texto pelas skills textuais do catálogo (`text-improvement`, `text-review`,
   `deduplication-review`, `inconsistency-detection`, `missing-info-analysis`),
   sem mudar o sentido; links internos apontam para a canônica. Os princípios da
   lei valem para páginas, skills e regras, adaptados ao meio: um dono por fato,
   referência em vez de cópia, nada especulativo.
9. Escrever no Notion é permitido; e-mail e comentário no Jira exigem OK
   explícito do operador.

Procedimento passo a passo: [procedure.md](references/procedure.md).
