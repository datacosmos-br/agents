---
description: Verbos de domínio, execução local, prazos, testes e entrega
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# Comandos canônicos

Agentes, skills, packs, fórmulas, moléculas e Beads usam o executor da aplicação
gestora uma vez por comando local (`<aplicação> run -- COMANDO [ARG...]`). Ele
delega ao executor da infraestrutura, que seleciona o backend e avisa quando
não há limites. Skills portáveis que vedam a aplicação gestora usam o executor
da infraestrutura do projeto. Preserve bootstrap, fila do Make, receitas
internas, hooks e CI.

Use os verbos de domínio do projeto conforme a [lei](../law.md). Em
`<aplicação> <comando> <subcomando>`, cada operação entrega o ciclo completo.
CLI e API acionam o mesmo serviço por portas injetadas. Regras e recursos vêm
da configuração. Adaptadores reutilizáveis isolam as ferramentas. Corrija
capacidade ausente ou recusada no dono em fonte e testes. Não execute comandos
manuais, scripts avulsos ou inline nem ajuste diretamente o estado gerenciado.
Sem o tracker, o orquestrador ou o cliente de forja, o comando emite WARNING com a ferramenta e o efeito
pendente, ou erro tipado; silêncio, falha anônima ou resultado fabricado é
falha gravíssima (`operator-order-2026-12-17-absent-tool-warns`, ADR-0006 da
aplicação gestora).

## Execução

Uma chamada governada por vez no diretório da worktree ou pelo verbo de lane.
O ambiente e a reescrita de comandos são automáticos. Não use prefixo de
reescrita, mudança de diretório, shell aninhado, encadeamento, redirecionamento,
pipe, fallback ou contorno de hook. Responda à recusa conforme o classificador
e a documentação do dono (`operator-order-2026-11-21-worktree-cwd-only`,
`operator-order-2026-11-21-no-forbidden-command-forms`).

Controle de versão, forge e tracker passam pelo fluxo de lane. Não chame
diretamente a CLI do tracker, do orquestrador ou do cliente de forja; o acesso
passa pelo verbo de domínio ou de lane. Mensagens
de commit e textos para tracker, forge ou mail vêm de arquivo pelo verbo de
domínio. Para aguardar CI, use a espera nativa do verbo de verificação da lane.
O adaptador acompanha os checks do SHA do PR até o resultado final, informando
progresso e duração. Resultado pendente, ausente ou de outro SHA bloqueia o merge.

Jobs pesados respeitam a admissão do host em prioridade idle. Verbo longo
roda destacado na worktree ou em subagente, informa progresso em até 10 s
e acorda a sessão ao terminar, sem loop de shell. Durante fila, CI, recusa
ou cota esgotada, avance trabalho independente e corrija a causa medida no
dono em coordenação com as demais sessões. Preserve gates e escopo
(`operator-order-2026-11-21-long-runs-in-background`,
`operator-order-2026-11-22-long-verbs-detached`).

Bloqueio por sobrecarga do host vira trabalho de desempenho. Meça o gargalo
e corrija no dono (a aplicação gestora, `~/flext` ou `~/rope`), por fix, forward,
adopt e collaborate sobre a ponta da sessão que já trabalha ali: adote por
merge `--no-ff` dessa ponta ([doutrina, item 4](agent-delivery-doctrine.md))
e nunca tome a lane de uma sessão ativa. Quando o
host liberar, um agente abre o PR, que segue até a integração, e a sessão
retoma o seu plano. O mesmo protocolo rege o hotfix de falhas da aplicação gestora
(`operator-order-2026-12-17-overload-optimizes-owners`).

Toda operação acima de 120 s, inclusive espera e suíte completa, é falha
gravíssima. Meça fila e execução, perfile e corrija o dono sem abandonar o
ciclo. A classificação preserva os prazos técnicos. Cada comando tem prazo
de 120 s e a suíte nativa completa de 240 s, sujeitos a prazo menor do
projeto. O gate do PR respeita `gates.pr_budget_minutes` em
`config/governance.json`. Teste acima de 2 s incluindo setup e teardown
exige profiling causal e otimização verificada. Limite duro por teste de 20 s
(`operator-order-2026-10-24-make-always-with-timeout`,
`operator-order-2026-11-15-ci-test-budget`).

## Validação

Nos projetos internos, só `make setup` publica no host, instala offline os
locks commitados, sincroniza e autoriza a worktree, mesmo sob carga. Quem
reescreve `.envrc` o reautoriza. Só `make upg` muda locks, pins e versões.
Declare verbos e ações pre/post em `custom.mk` com a configuração do projeto.
Forks externos mantêm os verbos e hooks do upstream
(`operator-order-2026-11-26-setup-usable-upg-only-updates`,
`operator-decision-2026-11-21-setup-publishes-upg-bumps-monopoly`,
`operator-order-2026-11-21-setup-self-sufficient`).

Siga a [doutrina de entrega](agent-delivery-doctrine.md#o-ciclo-de-entrega)
e [hook e staging](make-check-uma-vez.md). Os gates cobrem fonte, testes,
exemplos e scripts. A CI verifica geração, formato, fix, lint, tipos e testes
incrementais. Cada arquivo gerado identifica seu escritor e verbo de geração.
Só o escritor altera seus blocos, subordinado à regra vigente.
Fora do ciclo, só diagnostique gates vermelhos. Check full, testes full e
`make mod` exigem ordem explícita do plano ou operador. Não existe `make ci`.

Use o verbo de testes declarado pelo projeto (`make tests` onde adotado,
`make test` nos demais). O incremental usa Testmon persistente, substituído
só por migração de schema. Execução vazia exige integridade do cache.
Só o full sem Testmon declara o tempo da suíte. Testes exigem estado privado
gravável, sem config viva, credenciais, sockets de runtime ou controle de
serviço. Sem isolamento, a entrada falha. Aceitação usa candidato separado
e publica evidência. Hook, sandbox e MCP só chegam à coorte autorizada.
Prove a inicialização do hook na plataforma destinatária
(`operator-decision-2026-11-26-full-verbs-on-request-precommit-equals-ci`).

## Entrega

Sem tracker local, o fluxo de lane cria a worktree da base declarada.
Confira o estado antes e depois, prepare caminhos explícitos e grave só o
índice. Com o ciclo verde, publique a branch e abra PR. Hooks não esperam
a fila full. Integre avanços e adoções autorizadas por merge sem fast-forward.
Fatias relacionadas podem ter validação conjunta e PR único com evidência
por Bead (`operator-decision-2026-11-22-aggregate-prs-own-load`).

Antes de avançar, integre o PR revisado na ponta com CI verde no SHA exato e
prove o runtime ativo. Omitir o PR é falha grave. Encerre a lane pelo
[procedimento de fim de lane](../coordination/lane-collision.md).
Use a varredura do projeto para limpar worktrees e branches
(`operator-order-2026-11-21-integration-pr-every-phase`).

O escopo autoriza publicação e prova em runtime. Quem encontra falha,
aviso ou achado na ponta corrige no dono no mesmo ciclo, inclusive hooks
e CI. Defeito de dependência exige hotfix imediato na ponta do dono pelo
mesmo ciclo de PR, sincronização e nova prova no consumidor. Cite o SHA
completo observado pelo fluxo de lane
(`operator-decision-2026-11-21-hooks-and-ci-own-gates`,
`operator-order-2026-11-21-done-no-excuses`).
