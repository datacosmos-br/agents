# Execução de plano com gitflow, beads e Gas City

Padrão para conduzir qualquer plano longo (épico, hotfix, bugfix) até o fim sem estourar o
contexto. O handoff é o contexto durável; a conversa é descartável. Vale quando o projeto
declara Beads e Gas City como tracker e despachante; sem essa seleção explícita, use o
tracker e os gates declarados pelo projeto e não tente despachar por um runtime ausente
ou suspenso.

## 1. Handoff primeiro (goal ≤ 4k tokens)

A cada fronteira (fim de fase, troca de sessão, compactação, bloqueio), recrie o plano
como handoff em um arquivo do workspace de planos. O handoff tem:

- **Goal**: o objetivo em texto curto, **no máximo ~4k tokens** - cabe no orçamento de
  instrução de uma sessão nova e basta para executar sem reler a conversa.
- **Regras da retomada**: o que vale em toda retomada (protocolo, verbos, restrições).
- **Tabela de estado**: por slice/fase - bead, estado (`FEITO/EM EXECUÇÃO/DESPACHADO/BLOQUEADA`),
  evidência (PR, SHA, comando).
- **Próximo passo**: o comando concreto para retomar.
- **Defeitos conhecidos e donos**: para não redescobrir.
- **Decisões pendentes do operador**.
- **Lições operacionais** da sessão.

Não escreva o handoff a partir de memória: derive-o de `gc bd`, `git log`, `gh pr list` e dos
logs medidos.

O teste de um bom handoff: quem nunca viu esta conversa retoma o próximo comando exato e
confia no que já está feito, sem redescobrir. Para isso:

- **Reconcilie antes de gravar.** Confira cada afirmação contra git, tracker e PR no
  momento da escrita; o que não foi conferido sai rotulado como não verificado.
- **Grave ao longo do trabalho**, não em rajada no fim: decisão, unidade pousada,
  adiamento e lição entram no registro quando acontecem
  (`rules/workflow/context-record.md`), e o que foi tentado, descartado ou decidido nunca
  existe só no contexto.
- **Sessão sem diff também grava.** Árvore limpa é um fato a declarar, não motivo para
  pular o registro: restrições permanentes, pins e o modo como o sistema que funciona
  quebra valem mais que o commit; nunca fabrique um commit para parecer produtivo.
- **Fecho sem prompt de retomada.** Quando a continuação já existe e foi reconciliada com
  o estado real, feche o registro do mesmo jeito (estado, lições, ambiente limpo,
  processos que você iniciou encerrados); se estiver desatualizada, atualize-a antes de
  fechar.
- **Quem iniciou outras sessões fecha por último.** O registro da sessão-mãe relata o
  desfecho de cada filha a partir do estado real: filha ativa fica aberta e é registrada
  como ativa; filha que parou sem fechar permanece aberta (`OPEN`) até haver um
  bloqueador medido, e só então é nomeada `BLOQUEADA` com o bloqueador registrado; nunca
  é encerrada em nome dela.

## 2. Beads são a verdade da execução

- Um bead por slice, com escopo e aceite; dependências explícitas (`gc bd dep add`).
- Claim antes de editar; feche com evidência nas 4 fontes (registro, git, medição, intenção):
  motivo de fechamento, notas de evidência e selo `val<stamp>`.
- Ao adotar lane alheia ociosa: siga a regra de abandono declarada (idle sem atividade
  além do limiar configurado, tipicamente 1h), com prova de que o dono parou (sem
  processo ou sessão viva), transferência no tracker e preservação do WIP sujo no forge
  antes de assumir. Anuncie `[coord]` e registre na bead; nunca descarte conteúdo -
  release forçado só com lease expirada e sessão morta.
- Nunca crie bead paralela para defeito que já tem dono: adjudique escopo, dependências
  e papel no workflow primeiro; se for duplicata, anexe evidência à existente e feche a
  duplicata com `SUPERSEDED: <bead sobrevivente> + evidência`.

## 3. Gitflow por tipo de mudança

Toda lane usa a identidade `wip/<bead-id>` (regra da lane). Épico, hotfix, bugfix e docs
são escopos da mudança - vão no título do commit/PR (`feat:`, `fix:`, `hotfix:`, `docs:`)

- não ramos diferentes.

| Tipo               | Ramo                                                                                        | Pouso                                              |
| ------------------ | ------------------------------------------------------------------------------------------- | -------------------------------------------------- |
| épico              | `wip/<bead>` cortada da ponta da integração do projeto (ex.: `0.12.0-dev`, `dc-use`, `dev`) | uma slice = um PR para a integração, merge commit  |
| hotfix/bugfix/docs | `wip/<bead>` cortada da ponta                                                               | PR curto para a integração; nunca pule a validação |

Nunca empurre direto na branch de integração. `git fetch` e absorva a ponta por
`git merge --no-ff` antes de cada checkpoint, nunca rebase/reset/force/stash. Uma lane
entrega UM PR e só é aposentada (worktree+branch) depois de: integração provada (merge no
ramo de integração), declaração de conclusão/obsolescência pelo dono ou operador,
preservação de cada contribuição no forge com manifesto e HEAD exatos, e confirmação de
que a lane não está protegida, viva ou `in_progress`.

## 4. Gas City despacha, a sessão coordena

- Despache a slice pelo workflow: `gc sling <rig>/gc.run-operator <bead> --on implement
  --var push=true --var open_pr=true` (ou o alvo que `gc session list` mostra vivo no
  rig). **Um workflow por bead** - verifique antes (`gc bd show <bead>`, convoy/drain
  unit) e nunca crie duplicado: um sling sobre bead já expandida só re-roteia.
- Acompanhe pelos donos, não por polling: `gc bd`, `gc session list`, journal do
  supervisor, `gh run watch` para o gate.
- O worker entrega o PR; a sessão valida (diff no aceite, teste que falha sem a mudança),
  roda o gate obrigatório (`verify`), mergeia e registra o merge na bead de entrega. Os
  beads de controle do workflow (`implement` root, drain unit, step specs) são
  fechados pelo `core.control-dispatcher`/reconciliação do convoy; feche à mão só o
  que ele não avança, e registre o defeito no dono.
- Se o worker morrer/ociosar: `gc bd unclaim <bead> --force` com lease expirada, adote
  o diff, teste em cgroup, commite pelo hook, empurre e abra o PR.
- Defeito de infraestrutura (ex.: Actions desabilitado no repo) é corrigido no dono, nunca
  contornado por `--admin` sem a decisão do operador.

## 5. Subagentes para fan-out

Use subagente para trabalho independente e paralelizável (pesquisa, censo, revisão de
diff, implementação de uma slice isolada). O contexto principal guarda o plano, as
decisões e as evidências resumidas; cada subagente recebe um prompt autocontido com o
goal, as regras, os paths e o formato de retorno esperado. Nunca delegue a decisão de
escopo nem o merge.

## 6. Disciplina de fase

Uma fase por vez: valide 100% (merge na integração + prova no runtime real) antes da
próxima. Não inicie escopo novo enquanto sua lane estiver aberta. Um gate vermelho é
corrigido na causa, não explicado.

## 7. Recursos

Compile/teste pesado em área travada de cgroup:
`systemd-run --user --scope -q -p CPUQuota=200% -p MemoryMax=8G -- <cmd>`.
Um verbo pesado por vez; o load alto do host é consequência, nunca desculpa.
