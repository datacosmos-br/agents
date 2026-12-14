---
description: Verbos declarados chamam ferramentas nativas; locks, execuções pesadas, deadlines, verbos de teste, entrega
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# Comandos canônicos

Agentes, skills, packs, fórmulas, moléculas e Beads usam uma vez por comando
local `ai-hub run -- COMANDO [ARG...]`. O Hub delega a `flext-infra run --`,
que escolhe o backend e avisa se executar sem limites. Skills portáveis que
proíbem o Hub usam o runner da Infra do projeto. Preserve bootstrap, fila do
Make, receitas internas, hooks e CI.

Use verbos nativos da [lei](../law.md) em fonte, testes, exemplos e scripts.
Confira `git status` antes e depois. Só commite o índice com caminhos explícitos
e mensagem em arquivo. Siga [hook e staging](make-check-uma-vez.md). Integre
avanços com `git merge --no-ff`. Faça push e abra PR com `--body-file`.
Antes de avançar ou concluir, integre o PR revisado com CI verde no head exato.
Omitir o PR é falha grave
(`operator-order-2026-11-21-integration-pr-every-phase`).

A [doutrina de entrega](agent-delivery-doctrine.md#o-ciclo-de-entrega) define a
ordem dos gates. Fora do ciclo, só execute um gate para diagnosticar falhas.
Check full, testes full e `make mod` exigem ordem explícita do operador ou do
plano. Não existe `make ci`.

Nos nossos repositórios, `make setup` instala offline os locks commitados e deixa o
checkout pronto. Só `make upg` muda locks, pins e versões. Rode `make setup` e
`ai-hub run -- make check`. Em seguida, rode `ai-hub run -- make tests` nos projetos
FLEXT (ADR-038) e no agents, projetado pelo flext-infra (ADR-0044), ou
`ai-hub run -- make test` nos demais. A CI verifica o commit e bloqueia falhas de
geração, formato, fix, lint, tipos e testes incrementais. Declare verbos próprios e
ações pre/post dos verbos comuns no `custom.mk` com os valores de configuração do
projeto. Forks externos mantêm os verbos e hooks do upstream
(`operator-order-2026-11-26-setup-usable-upg-only-updates`,
`operator-decision-2026-11-26-full-verbs-on-request-precommit-equals-ci`). Escopo
autoriza publicação e prova em runtime. Repare hooks, CI e achados de integração
vermelhos no dono e siga a [lei 8–10](../law.md)
(`operator-decision-2026-11-21-hooks-and-ci-own-gates`). Trabalho longo, fila e CI rodam
em background ou subagente enquanto trabalho independente avança. Jobs pesados passam
pela admissão do host em prioridade idle
(`operator-order-2026-11-21-long-runs-in-background`); carga do host, recusa de
admissão, fila e cota de API esgotada nunca param uma fatia: o agente continua e corrige
a causa medida no dono, coordenando com as outras sessões, sem enfraquecer regras FLEXT
nem mudar o que lint, CI e verbos make checam
(`operator-decision-2026-11-22-aggregate-prs-own-load`). Recusa ou verbo lento é defeito
de custo: perfile e pouse otimização com os mesmos achados e contrato Make, anunciada às
sessões donas. Repositório sem `.beads/` não tem lane do projeto; sua lane é
`git worktree add` da base declarada. Verbo longo de terminal de agente roda destacado
no worktree (`setsid nohup ai-hub run -- make <verbo>`, saída em `<worktree>/nohup.out`)
e é aguardado por um `tail --pid=<pid> -n 0 -f <worktree>/nohup.out` em background,
nunca loop de shell (`operator-order-2026-11-22-long-verbs-detached`). Um gate de pull
request cabe em `gates.pr_budget_minutes` (`config/governance.json`). Todo comando roda
sob o deadline de 120 s de `operator-order-2026-10-24-make-always-with-timeout` a menos
que o projeto declare mais apertado, e timeout é falha corrigida na causa. Verbos de
teste: o incremental roda Testmon no banco persistente, substituído só pela migração de
schema; o full roda sem ele e sozinho declara o tempo da suíte. Execução vazia é cache
hit com integridade checada. Testes automatizados usam estado privado gravável sem
acesso à config viva, credenciais, sockets de runtime ou controle de serviço. O ponto de
entrada de teste falha se não estabelecer isolamento. Aceitação de runtime usa candidato
separado e publica evidência. Publicação de hook, sandbox e MCP vale só para a coorte
autorizada. Aceitação de hook prova que o executável inicia na plataforma destinatária.
A suíte nativa completa termina em 240 s, sujeita a deadline mais estrito. Teste
individual acima de 2 s, com setup e teardown, exige profiling causal e otimização
verificada. Todo teste tem limite duro de 20 s
(`operator-order-2026-11-15-ci-test-budget`). Arquivo gerado nomeia seu escritor e
comando de regeneração; bloco escrito por ferramenta muda só por ela e perde para
qualquer regra contrária. Texto para tracker, forge ou mail vem de arquivo (`--file`,
`--body-file`, ou `xargs -0 -a <arquivo>` sem flag de arquivo). Invocações de shell
rodam um comando governado por chamada, sem prefixo `rtk` (o hook do rtk reescreve
comandos elegíveis e nunca `git`), sem `;`/`&&`, pipes, `&`, `/dev/null` ou
redirecionamentos, `cd`, `env -C` ou `-C` de ferramenta (`git -C`, `go -C`, `make -C`;
um comando de lane roda no worktree ou pelo verbo de lane, com direnv e rtk
automatizando; `operator-order-2026-11-21-worktree-cwd-only`), ou fallback `||`, e nunca
burla hook. Shell aninhado (`sh -c`, `bash -c`) não é comando simples; stage, commit e
push são chamadas separadas. Negação de hook ou classificador é respondida na forma da
mensagem e dos docs do dono, nunca por retry reescrito ou fallback cru; verbo recusado é
reparado no dono. `git`/`gh`/beads via o verbo de lane; sem subverbo, avise o dono do
verbo e use direto; uma espera é um comando nativo de observação
(`gh pr checks --watch`, `gh run watch`), nunca loop de shell
(`operator-order-2026-11-21-no-forbidden-command-forms`). Ferramentas declaradas
(`python`, `uv`, `pytest`, etc.) rodam pelo verbo do projeto; capacidade faltando
estende esse dono. `make setup` é o único verbo que publica (registro de ferramentas do
host incluído) e `make upg` o único que muda versão
(`operator-decision-2026-11-21-setup-publishes-upg-bumps-monopoly`); setup confia,
sincroniza e faz `direnv allow` de novo worktree, carga do host nunca o recusa, e todo
verbo ou ferramenta que reescreve `.envrc` o reautoriza
(`operator-order-2026-11-21-setup-self-sufficient`); nunca rode comando silencioso acima
de 10 s sem progresso, e use o verbo de varredura de worktree do projeto para limpar
worktree/branch.

## Entrega

Commit e push exigem [ciclo verde](agent-delivery-doctrine.md#o-ciclo-de-entrega).
Hooks não esperam a fila full. CI de integração decide o merge. Só `make setup`
publica no host. O fim de trabalho longo acorda a sessão. Adote outras lanes sem
esperar, via merge `--no-ff`. Fatias relacionadas podem usar esse merge, validação
conjunta e PR único com CI verde e evidência por Bead
(`operator-decision-2026-11-22-aggregate-prs-own-load`). Conclusão exige merge
na ponta e prova em runtime. Quem achar falha, aviso ou achado na ponta corrige
no ciclo, qualquer que seja a origem. Cite o SHA completo lido do Git
(`operator-order-2026-11-21-done-no-excuses`).
