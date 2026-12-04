---
description: Verbos declarados chamam ferramentas nativas; locks, execuções pesadas, deadlines, verbos de teste, entrega
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# Comandos canônicos

Toda operação usa seu verbo nativo declarado ([lei](../law.md)). Gates cobrem fonte,
testes, exemplos e scripts. Setup instala os locks
commitados offline; upg muda pins. Prepare paths explícitos, commite de arquivo de mensagem, mescle a ponta movida com `git merge --no-ff`, faça push e abra o PR com
`--body-file`. Hooks nativos de commit e push rodam os checks declarados só no índice,
então leia `git status` antes de commitar: edições não staged ficam fora do commit
validado. O CI de integração exigido passa no head exato do PR antes do merge revisado.
Cada fase do plano, e o fim do plano, termina com seu PR mesclado na branch de integração
antes da próxima fase; faltar o PR de integração é falha grave
(`operator-order-2026-11-21-integration-pr-every-phase`). O ciclo ordenado
pertence à [doutrina de entrega](agent-delivery-doctrine.md#o-ciclo-de-entrega); fora dele
um agente roda um gate à mão só para diagnosticar vermelho. Check full, testes full e
`make mod` exigem ordem explícita do operador ou do plano; não existe `make ci`. Nos nossos
repositórios `make setup` deixa o checkout utilizável e nunca atualiza: todo lock, pin e
versão muda só no `make upg`. Nos repos não-FLEXT as linhas são `make setup`, `make check`,
`make test`. Para projetos FLEXT ADR-038, ambos rodam `make setup`, `make check`,
`make tests`. Ambos bloqueiam em geração, formato, fix, lint, tipos e testes incrementais;
o CI verifica o candidato commitado. Um projeto adiciona seus verbos e ações pre/post dos verbos comuns no
`custom.mk`, com valores das suas sobrescritas de config. Um fork externo mantém verbos e hooks
do upstream (`operator-order-2026-11-26-setup-usable-upg-only-updates`,
`operator-decision-2026-11-26-full-verbs-on-request-precommit-equals-ci`). Escopo autoriza
publicação e prova em runtime. Repare hooks, CI e achados de integração vermelhos no dono
e siga a [lei 8–10](../law.md)
(`operator-decision-2026-11-21-hooks-and-ci-own-gates`).
Trabalho longo, fila e CI rodam em background ou subagente enquanto trabalho
independente avança. Jobs pesados passam pela admissão do
host em prioridade idle (`operator-order-2026-11-21-long-runs-in-background`); carga do
host, recusa de admissão, fila e cota de API esgotada nunca param uma fatia: o agente
continua e corrige a causa medida no dono, coordenando com as outras sessões, sem
enfraquecer regras FLEXT nem mudar o que lint, CI e verbos make checam
(`operator-decision-2026-11-22-aggregate-prs-own-load`). Recusa ou verbo lento é defeito de
custo: perfile e pouse otimização com os mesmos achados e contrato Make, anunciada às
sessões donas. Repositório sem `.beads/` não tem
lane do AI Hub; sua lane é `git worktree add` da base declarada. Verbo longo de terminal de agente roda destacado no worktree (`setsid nohup make <verbo>`, saída em
`<worktree>/nohup.out`) e é aguardado por um
`tail --pid=<pid> -n 0 -f <worktree>/nohup.out` em background, nunca loop de shell
(`operator-order-2026-11-22-long-verbs-detached`). Um gate de pull request cabe em
`gates.pr_budget_minutes` (`config/governance.json`). Todo comando roda sob o deadline de
120 s de `operator-order-2026-10-24-make-always-with-timeout` a menos que o projeto declare
mais apertado, e timeout é falha corrigida na causa. Verbos de teste: o incremental roda
Testmon no banco persistente, substituído só pela migração de schema; o full roda sem ele e
sozinho declara o tempo da suíte. Execução vazia é cache hit com integridade checada.
Testes automatizados usam estado privado gravável sem acesso à config viva,
credenciais, sockets de runtime ou controle de serviço. O ponto de entrada de teste falha se não
estabelecer isolamento. Aceitação de runtime usa candidato separado e publica evidência.
Publicação de hook, sandbox e MCP vale só para a coorte autorizada. Aceitação de hook prova
que o executável inicia na plataforma destinatária. A suíte nativa completa termina em
240 s, sujeita a deadline mais estrito. Teste individual acima de
2 s, com setup e teardown, exige profiling causal e otimização verificada. Todo teste tem
limite duro de 20 s (`operator-order-2026-11-15-ci-test-budget`). Arquivo gerado nomeia seu
escritor e comando de regeneração; bloco escrito por ferramenta muda só por ela e perde
para qualquer regra contrária. Texto para tracker, forge ou mail vem de arquivo
(`--file`, `--body-file`, ou `xargs -0 -a <arquivo>` sem flag de arquivo). Invocações de
shell rodam um comando governado por chamada, sem prefixo `rtk` (o hook do rtk
reescreve comandos elegíveis e nunca `git`), sem `;`/`&&`, pipes, `&`, `/dev/null` ou
redirecionamentos, `cd`, `env -C` ou `-C` de ferramenta (`git -C`, `go -C`, `make -C`; um
comando de lane roda no worktree ou pelo verbo de lane, com direnv e rtk automatizando;
`operator-order-2026-11-21-worktree-cwd-only`), ou fallback `||`, e nunca burla hook. Shell
aninhado (`sh -c`, `bash -c`) não é comando simples; stage, commit e push são chamadas
separadas. Negação de hook ou classificador é respondida na forma da mensagem e dos docs do dono, nunca por retry reescrito ou fallback
cru; verbo recusado é reparado no dono. Criação de lane, commit, push, PR, merge e aposentadoria passam pelos verbos de lane; uma espera é um comando nativo de observação (`gh pr checks --watch`,
`gh run watch`), nunca loop de shell
(`operator-order-2026-11-21-no-forbidden-command-forms`).
Para `git`, `gh` e `bd` vale a regra especial do operador de 04/12/2026, em toda sessão,
plano e projeto: primeiro ache o subverbo de `ai-hub wip` que substitui o comando no ciclo e
use-o. Se nenhum subverbo cobre o passo, ou se ele falha, mande mensagem à sessão dona do
ai-hub com o comando, o erro e a lacuna, e só então rode o comando direto para não parar o
ciclo (`operator-order-2026-12-04-wip-first-git-gh-bd`).
Ferramentas declaradas (`python`, `uv`, `pytest`, etc.) rodam pelo verbo do projeto;
capacidade faltando estende esse dono. `make setup` é o único verbo que publica (registro de ferramentas do host
incluído) e `make upg` o único que muda versão
(`operator-decision-2026-11-21-setup-publishes-upg-bumps-monopoly`); setup confia,
sincroniza e faz `direnv allow` de novo worktree, carga do host nunca o recusa, e todo verbo
ou ferramenta que reescreve `.envrc` o reautoriza
(`operator-order-2026-11-21-setup-self-sufficient`); nunca rode comando silencioso acima de
10 s sem progresso, e use o verbo de varredura de worktree do projeto para limpar
worktree/branch.

## Entrega

Uma lane commita e faz push com seu
[ciclo de entrega](agent-delivery-doctrine.md#o-ciclo-de-entrega) verde; os hooks rodam seus
gates e nunca esperam na fila full, e o CI de integração decide o merge. Só
`make setup` publica no host e só `make upg` muda versões. Trabalho longo roda em background
ou subagente, e seu fim acorda a sessão. Trabalho de outra lane é integrado, nunca esperado:
mescle a branch `--no-ff` ou `git cherry-pick -x` os commits. Fatias relacionadas podem
mesclar `--no-ff` numa lane, ser validadas juntas e pousar como um PR com um CI verde, cada
Bead registrando sua evidência (`operator-decision-2026-11-22-aggregate-prs-own-load`). Done
é mesclado na ponta e ativo em runtime com prova.
Teste, warning ou achado vermelho na ponta é corrigido no mesmo ciclo por quem o
encontra; "pré-existente" e "de outra lane" nunca o adiam, e um commit é nomeado pelo SHA
completo lido do Git, nunca adivinhado (`operator-order-2026-11-21-done-no-excuses`).
