---
description: Beads registra estado de execução só onde explicitamente selecionado
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-17","route:personal"]'
---

# Rastreabilidade de Beads

Só seleção explícita de projeto ou operador ativa Beads, nunca um diretório `.beads/`,
binário ou endpoint; nada sonda, inicializa ou escreve um tracker não selecionado, e um
suspenso não recebe comando nem substituto. `bd` instalado pelo setup não seleciona
nada. Sem seleção — sessão em nuvem, CI, clone avulso, máquina sem cidade Gas City —
`bd` não é exigido nem usado: nada de `bd init`, banco embutido ou endpoint adivinhado;
as demais regras seguem, e o PR carrega intenção, escopo, bead existente, evidência dos
gates e bloqueios, que a sessão Gas City que retomar registra
(`operator-order-2026-12-12-beads-only-where-selected`). Cada mudança de bead é checada
contra estado registrado, histórico de integração, realidade medida e código integrado;
a bead, nunca a realidade, é corrigida, e uma premissa aposentada fecha como obsoleta.
Inventários conclusivos são ilimitados e planos; outras leituras ficam limitadas. Uma
reivindicação precisa de dono vivo, um adiamento de gate atual, um pai fechado sem filho
aberto; bugs ficam na raiz. Cada tracker tem um dono de curadoria, cada fechamento
carrega uma prova decisiva, e estagnação nunca fecha uma demanda real. Escritas em massa
vão em pequenos lotes registrados, cada bead relida antes. `TODO.md` é a visão gerada
pelo AI Hub das issues abertas, nunca uma entrada. Todo item não-terminal carrega
`aihub_project_id` do projeto dono; criação sem ele é defeito no criador e bloqueia a
publicação do TODO no maintain, que não infere atribuição.

Os projetos de código não declaram nem conhecem o AI Hub, o Gas City ou o Beads:
nenhum `.beads/`, skill ou ferramenta desses produtos é projetado no checkout. Quem
indica a adoção é o AI Hub, que configura o agente no escopo do usuário e só injeta o
runtime se ele estiver disponível no host (ordem do operador 2026-12-13).

Funcionalidade nova tem um worktree e uma bead de épico com o plano completo; cada fase
é uma bead filha com ciclo completo, PR na ponta de integração, merge e bead fechada,
antes de outra bead começar (`operator-order-2026-12-05-feature-epic-phase-cycle`).
Bugfix usa worktree dedicado e ciclo curto; hotfix usa o ciclo acelerado na ponta
([doutrina](agent-delivery-doctrine.md)).

Todo lane percorre o ciclo completo FLEXT SOP DONE, sem interrupção: merge na ponta de
integração, revisão independente APROVADA no head mesclado, runtime provado, `ai-hub wip
close` e lane aposentada
(`~/ai-hub/docs/adr/0045-ai-hub-as-glue.md`; `~/flext/docs/standards/engineering-sop.md`).
A sessão que é dona de uma lane aquém do DONE não abre outra; a única exceção é um hotfix
cujo único fim é destravar o ciclo dessa lane, e ele fecha primeiro. Acumular lanes ou
PRs abertos é violação: drene-os antes de qualquer trabalho novo
(`operator-order-2026-12-17-sop-done-enforced`). O cumprimento é fato de ferramenta, não
de texto: o AI Hub recusa a violação e a ordem `sop-done-sweep` (gcp-c8e, dono
`~/ai-hub`) fecha o que já está DONE.

Para os projetos do Marlon, OpenViking é a memória primária. No início de sessão,
retomada e revisão de plano, recupere a preferência global e o checkpoint do projeto.
Forks seguem o workflow e CI do upstream. Para nossos projetos FLEXT, aplique o SOP e
DONE do FLEXT. Reconcilie memória, ADRs, o tracker selecionado e docs de operações com
Git, CI e runtime observado. Pouse esse alinhamento primeiro na ponta de integração com
um merge não-fast-forward. Use o CI projetado pelo flext-infra gen para cada projeto
FLEXT. Corrija drift no dono do gerador e regenere. Verifique setup, check primário
rápido e testes offline rápidos no SHA integrado. Registre o SHA, a execução de CI e a
próxima bead no OpenViking. Atualize o checkpoint a cada milestone e acompanhe a
execução até a aceitação final. Pergunte ao operador quando um conflito material
sobreviver à verificação e continue trabalho independente.
