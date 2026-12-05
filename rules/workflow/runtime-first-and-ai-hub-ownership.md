---
description: O AI Hub é dono de toda projeção; config tem uma SSOT; FLEXT não consome nada do AI Hub
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-24","route:personal"]'
---

# Propriedade do AI Hub

A ordem de entrega, adoção e propriedade de vermelhos está na
[doutrina de entrega do agente](agent-delivery-doctrine.md); falhas de ambiente na
[lei 13](../law.md). Esta regra acrescenta os fatos de propriedade:

- Nunca edite à mão uma home de agente viva, uma projeção gerada, política OpenMoat, o
  grafo CRG ou o store OpenViking, e nunca rode seus comandos fora do AI Hub. O AI Hub é o
  único projetor e publicador. O dono de hooks é a coorte que o AI Hub declara atualmente
  (`config/agents.yaml`, AI Hub ADR-0045/0030), nunca presumida.
- Toda config vive em `config/` do AI Hub sob seu domínio dono (workspaces, agents, tools,
  mcp, models, services) com uma SSOT; um projeto ajusta só pela sua override, e um
  worktree herda as permissões do seu workspace. Nunca duplique ou mantenha declaração não
  usada.
- Projetos FLEXT não consomem configuração do AI Hub (FLEXT ADR-036); uma ferramenta de
  host como Cubic entra pelos verbos existentes, condicionada a uma credencial que o AI Hub
  entrega.
- Use sempre o FLEXT mais novo da branch de integração.
- Alinhe com toda outra sessão antes e durante o trabalho pelo canal de coordenação
  declarado (o canal de mail entre sessões; a Bead dona quando indisponível),
  compartilhando o commit e a branch exatos para qualquer lado adotar por merge `--no-ff`
  em vez de duplicar. Um defeito do OpenMoat é levantado com a sessão do OpenMoat ali.
