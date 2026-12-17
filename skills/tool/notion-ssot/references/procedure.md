# Procedimento notion-ssot

1. **Inventário.** Busque o tema em todos os workspaces conectados e liste as
   páginas candidatas com URL, workspace, última edição e trecho.
2. **Canônica.** Escolha a página da Datacosmos HQ. Página encontrada só fora da
   HQ (a Home HQ, por exemplo) migra para a HQ: a nova página registra a origem
   apontando à antiga, e a antiga recebe no topo um aviso com o link do destino.
   Crie a página só quando nenhum workspace tiver o tema, no lugar que a
   estrutura da HQ reserva ao tipo (projeto, decisão, reunião, guia).
3. **Fontes.** Leia o dono de cada fato, nesta ordem: e-mail enviado pelo
   operador, e-mail recebido, Jira pelo MCP Atlassian, Drive, reuniões e agenda
   pelos conectores; depois o repositório na ponta, PR e CI
   (`ai-hub wip reviews --state all`) e o bead (`ai-hub wip bead --action show`). Registre o que não
   pôde ser lido e por quê. O bead orienta a revalidação, mas a página cita a
   fonte que prova o fato (arquivo, doc ou ADR, PR, Jira, e-mail, Drive, reunião
   ou agenda), nunca o bead.
4. **Revalidação.** Marque cada afirmação e pendência da canônica e das
   duplicatas como vigente, superada (com o fato novo e a fonte) ou não
   verificada (com o motivo).
5. **Escrita.** Atualize a canônica com edição mínima: estado atual no topo,
   datado, com a fonte ao lado; histórico preservado com a data original.
6. **Fusão.** Traga para a canônica o conteúdo único de cada duplicata; no topo de
   cada duplicata, um aviso com o link da canônica e a indicação de histórico.
7. **Propagação.** Corrija o mesmo estado superado em toda outra página que o
   afirma, ou ponha nela o aviso de superado com o link da canônica.
8. **Direção.** Troque toda menção a bead nas páginas pela fonte em código, doc
   ou PR; remova links para o Notion do código e dos docs do repositório.
9. **Registro.** No bead do trabalho (que pode apontar para o Notion): páginas
   criadas, fundidas e migradas, links, contradições e o que ficou sem verificar.
