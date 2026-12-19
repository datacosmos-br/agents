---
description: Valores de ambiente obrigatórios, credenciais de serviço e o keyring do operador
capsule_summary: |
  Todo daemon e spawner do AI Hub roda o binário integrado mais recente. O AI Hub
  entrega gatilhos e MCP de CRG e OpenViking a todo agente, repositório e worktree
  configurado. Runtime, hook ou MCP falhando bloqueia trabalho dependente até
  ser verificado no seu consumidor real.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0016] Ambiente obrigatório

Só valores que nenhum dono tipado consegue derivar são obrigatórios. Cada um é lido uma
vez do ambiente do processo na fronteira tipada; um valor ausente, em branco,
conflitante, não expandido, inválido ou não autorizado falha antes de qualquer efeito,
nunca é aparado, reparado, substituído ou preenchido com default, e evidência nunca
mostra um segredo, fingerprint ou ambiente inteiro. Um serviço externo tem uma variável
de credencial para todo projeto e ferramenta; uma credencial ausente é a falha declarada
da ferramenta, nunca um modo degradado. Serviços recebem só seu subconjunto declarado de
credenciais pelo seu dono de deploy e armazenamento criptografado
(`LoadCredentialEncrypted=` sob systemd); uma credencial ausente falha a unit no
startup, e serviços nunca abrem o keyring do operador nem exportam variáveis de sessão
estaticamente.

Só o dono de credenciais do AI Hub reconcilia contas de proxy inscritas com o keyring
nativo na sessão desbloqueada do operador. O keyring retém a última revisão OAuth ou de
API confirmada; o proxy é dono do uso operacional e da renovação. Atualizações de
qualquer lado exigem o predecessor confirmado; revisões conflitantes param a
reconciliação. Revogação não pode restaurar um valor mais antigo. Um keyring trancado
deixa a sincronização pendente sem prompt de um daemon.

Todos os agentes em toda sessão e projeto usam o AI Hub de sistema instalado na ponta de
integração atual para todas as operações. Onde o AI Hub não está instalado (sessão em
nuvem, CI, clone avulso, máquina sem cidade Gas City), roda-se o verbo nativo que ele
chamaria ([comandos canônicos](../workflow/canonical-commands.md)), e o tracker segue a
[rastreabilidade de Beads](../workflow/beads-traceability.md). O operador concede
autorização permanente para operações através do AI Hub. Todo daemon e spawner deve
rodar o binário integrado mais recente do AI Hub. O AI Hub propaga gatilhos e acesso MCP
de CRG e OpenViking a todo agente, repositório e worktree configurado. Verifique a
revisão que serve, cada evento de hook e cada MCP no seu consumidor real. Falha de
runtime, hook ou MCP bloqueia trabalho dependente até ser reparada no seu dono.

O único proxy de modelos é o CLIProxyAPI, rodado pelo serviço de proxy do AI Hub a
partir do seu binário lançado mais novo instalado pelo mise; o proxy CCS, seu CLI,
perfis e skills são removidos, e qualquer processo ou regra que ainda os invoque é
defeito no seu dono. Interpretadores de hook resolvem para o runtime governado do
projeto, nunca um interpretador de sistema ou o caminho de outro checkout.
