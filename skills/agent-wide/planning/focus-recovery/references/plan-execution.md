# Execução de plano com gitflow, beads e Gas City

Padrão para conduzir qualquer plano longo (épico, hotfix, bugfix) até o fim sem estourar o
contexto. O handoff é o contexto durável; a conversa é descartável.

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

## 2. Beads são a verdade da execução

- Um bead por slice, com escopo e aceite; dependências explícitas (`gc bd dep add`).
- Claim antes de editar; feche com evidência nas 4 fontes (registro, git, medição, intenção):
  motivo de fechamento, notas de evidência e selo `val<stamp>`.
- Ao adotar lane alheia ociosa (>10 min, autorizado pelo operador na sessão): anuncie
  `[coord]`, registre na bead e nunca descarte conteúdo - `--force` só com lease expirada
  e sessão morta.
- Nunca crie bead paralela para defeito que já tem dono: anexe evidência à existente e
  feche a duplicata como superseded.

## 3. Gitflow por tipo de mudança

| Tipo | Ramo | Pouso |
| --- | --- | --- |
| épico | branch de integração do projeto (ex.: `0.12.0-dev`, `dc-use`, `dev`) | uma slice = uma branch `wip/<bead>` cortada da ponta, PR para a integração, merge commit |
| hotfix | `hotfix/<bead>` da ponta da integração | PR curto para a integração; nunca pule a validação |
| bugfix | `fix/<bead>` da ponta | idem |
| docs | `wip/<bead>` | idem |

Nunca empurre direto na branch de integração. Absorva a ponta por `git merge --no-ff`
antes de cada checkpoint, nunca rebase/reset/force/stash. Uma lane entrega UM PR e é
aposentada (worktree+branch) só depois da integração provada.

## 4. Gas City despacha, a sessão coordena

- Despache a slice pelo workflow: `gc sling <rig>/gc.run-operator <bead> --on implement
  --var push=true --var open_pr=true`. **Um workflow por bead** - verifique antes
  (`gc bd show <bead>`, convoy/drain unit) e nunca crie duplicado.
- Acompanhe pelos donos, não por polling: `gc bd`, `gc session list`, journal do
  supervisor, `gh run watch` para o gate.
- O worker entrega o PR; a sessão valida (diff no aceite, teste que falha sem a mudança),
  roda o gate obrigatório (`verify`), mergeia e fecha os beads do workflow com a URL do merge.
- Se o worker morrer/ociosar: `unclaim --force` com lease expirada, adote o diff, teste em
  cgroup, commite pelo hook, empurre e abra o PR.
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
