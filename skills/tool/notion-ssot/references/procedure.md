# Procedimento notion-ssot

0. **Conexão.** No OpenCode, limpe a credencial antiga (`opencode mcp logout
   notion`) e autentique (`opencode mcp auth notion` ou `/mcps` → notion → sign
   in), escolhendo Datacosmos HQ. Prove: `notion-get-self` responde Datacosmos HQ
   e o fetch da página SSOT do tema funciona. Sem a prova, não escreva no Notion,
   reporte "HQ não conectada nesta conexão MCP" com a evidência e siga nas outras
   superfícies.
1. **Inventário.** Busque o tema na Datacosmos HQ e liste as páginas candidatas
   com URL, workspace, última edição e trecho.
2. **Canônica.** Escolha a página da Datacosmos HQ. Página fora da HQ não é
   canônica, e a Home nunca é tocada. Crie a página só quando a HQ não tiver o
   tema, no lugar que a estrutura da HQ reserva ao tipo (projeto, decisão,
   reunião, guia).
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
   ou PR; remova links para o Notion do código e dos docs do repositório. Jira e
   Confluence nunca citam Notion nem bead: mantenha o fato técnico e a origem de
   código.
9. **Registro.** No bead do trabalho (que pode apontar para o Notion): páginas
   criadas, fundidas e migradas, links, contradições e o que ficou sem verificar.
