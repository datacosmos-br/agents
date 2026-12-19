---
description: O AI Hub é dono de toda projeção; config tem uma SSOT; FLEXT não consome nada do AI Hub
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-24","route:personal"]'
---

# [R0033] Propriedade do AI Hub

A ordem de entrega, adoção e propriedade de vermelhos está na
[doutrina de entrega do agente](agent-delivery-doctrine.md); falhas de ambiente na
[lei 13](../law.md). Esta regra acrescenta os fatos de propriedade:

- Nunca edite à mão uma home de agente viva, uma projeção gerada, política OpenMoat, o
  grafo CRG ou o store OpenViking, e nunca rode seus comandos fora do AI Hub. O AI Hub é
  o único projetor e publicador. O dono de hooks é a coorte que o AI Hub declara
  atualmente (`config/agents.yaml`, AI Hub ADR-0045/0030), nunca presumida.
- `AGENTS.md` compõe blocos de donos distintos: o prelúdio e a cápsula universais
  vêm do Agents/AI Hub; o escopo local do projeto - suas regras custom - pertence ao
  próprio projeto e é preservado abaixo deles nos `AGENTS.md` de projeto (o catálogo
  central publica só prelúdio e cápsula). Nenhum escritor altera o bloco do outro; a
  projeção de um `AGENTS.md` de projeto nunca apaga o escopo local, e o projeto o
  mantém atual e no seu tamanho.
- Toda config vive em `config/` do AI Hub sob seu domínio dono (workspaces, agents,
  tools, mcp, models, services) com uma SSOT; um projeto ajusta só pela sua override, e
  um worktree herda as permissões do seu workspace. Nunca duplique ou mantenha
  declaração não usada.
- Projetos FLEXT não consomem configuração do AI Hub (FLEXT ADR-036); uma ferramenta de
  host como Cubic entra pelos verbos existentes, condicionada a uma credencial que o AI
  Hub entrega.
- Use sempre o FLEXT mais novo da branch de integração.
- Alinhe com toda outra sessão antes e durante o trabalho pelo canal de coordenação
  declarado (o canal de mail entre sessões; a Bead dona quando indisponível),
  compartilhando o commit e a branch exatos para qualquer lado integrar pela doutrina de
  entrega em vez de duplicar. Um defeito do OpenMoat é levantado com a sessão do
  OpenMoat ali.
- Uma sessão, uma lane: trabalho concorrente roda só no worktree da sua lane; o checkout
  primário fica para o sweep e a integração, nunca para edição concorrente. Declare
  worktree, branch e Bead da lane ativa no canal de coordenação e mantenha o bead
  claimado com commit e push em dia. Lane só é aposentada após preservar cada
  contribuição em ref autorizada da forge vinculada à Bead, obter autorização do dono ou
  adotante e fazer fetch recente provando que nada é único. "Sem atividade" é o instante
  mais recente entre atualização do bead, commit ou push da branch, atualização de PR e
  modificação de arquivo na worktree; lane com edição ativa ou trabalho não commitado
  nunca é tratada como ociosa. O limiar é `coordination.abandonment_threshold_minutes`
  em `config/governance.json`, nunca um valor fixo neste texto. Lane ativa, index
  conflitado ou PR aguardando decisão nunca é retirada sem adjudicação do operador.
- Um worktree pertence à sessão da sua lane: nunca troque a branch nem o HEAD de um
  worktree que não é o da sua lane, nem reuse o nome de outra lane. Se a sua lane foi
  retirada ou a branch mudou sob você, recrie o worktree a partir da ref publicada da
  sua Bead e reaplique o trabalho por patch; o conteúdo já publicado nunca é perdido.
- Ferramentas do host nos [comandos canônicos](canonical-commands.md): sem `bd`, `gc` ou
  `gh`, o comando do AI Hub que depende da ferramenta ausente emite WARNING com a
  ferramenta e o efeito pendente, ou erro tipado
  (`operator-order-2026-12-17-absent-tool-warns`, AI Hub ADR-0006).
- Donos no protocolo de sobrecarga dos [comandos canônicos](canonical-commands.md):
  `~/ai-hub`, `~/flext` e `~/rope`; o mesmo protocolo rege o hotfix de falhas do AI Hub
  (`operator-order-2026-12-17-overload-optimizes-owners`).
- Veredito da [revisão independente](revisao-independente.md): o ship e o land do AI Hub
  exigem `gc.review.verdict=APPROVED` preso ao SHA do head do PR (AI Hub ADR-0045); o
  revisor o grava com `ai-hub wip approve --bead <id>` depois que o `wip save` abre o
  PR, e o autor nunca grava a própria aprovação
  (`operator-order-2026-12-17-reviewer-records-verdict`).
- `ai-hub wip close` nunca entrega trabalho (AI Hub ADR-0052).
