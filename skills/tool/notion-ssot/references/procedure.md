# Procedimento notion-ssot

1. **Inventário.** Busque o tema em todos os workspaces conectados e liste as
   páginas candidatas com URL, workspace, última edição e trecho.
2. **Canônica.** Escolha a página do workspace canônico; se não houver, crie-a no
   lugar que a estrutura do workspace reserva ao tipo (projeto, decisão, reunião,
   guia).
3. **Fontes.** Leia o dono de cada fato: arquivo do repositório na ponta, bead
   (`ai-hub wip bead --action show`), PR e CI (`ai-hub wip reviews --state all`),
   Jira pelo MCP Atlassian, e-mail e Drive pelos conectores. Registre o que não
   pôde ser lido e por quê.
4. **Revalidação.** Marque cada afirmação e pendência da canônica e das
   duplicatas como vigente, superada (com o fato novo e a fonte) ou não
   verificada (com o motivo).
5. **Escrita.** Atualize a canônica com edição mínima: estado atual no topo,
   datado, com a fonte ao lado; histórico preservado com a data original.
6. **Fusão.** Traga para a canônica o conteúdo único de cada duplicata; no topo de
   cada duplicata, um aviso com o link da canônica e a indicação de histórico.
7. **Propagação.** Corrija o mesmo estado superado em toda outra página que o
   afirma, ou ponha nela o aviso de superado com o link da canônica.
8. **Registro.** No bead do trabalho: páginas criadas, fundidas e migradas, links,
   contradições encontradas e o que ficou sem verificar.
