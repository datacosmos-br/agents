---
name: release-closeout
description: "Fecha uma integração com auditoria de resíduo, merge de superprojeto e evidência no tracker. USE FOR: release, fase ou lane for encerrado e precisar de fechamento atômico."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-09-10","usage:router"]'
  version: 1.2.0
---

# [S0010] Fechamento de release

Procedimento completo: [`references/procedure.md`](references/procedure.md) — preflight,
evidência exigida, auditoria de zero resíduo e fechamento atômico.

Ative antes de handoff, fechamento, integração ou auditoria de resíduo. Mantenha o
incremento aberto até runtime, gates, review, pouso, prova pós-merge e contrato de
tracker valerem. Durante suspensão de tracker, não crie tracker ou ledger substituto,
preserve evidência só em Git/PR/CI separadamente autorizados, e mantenha o incremento
aberto.

O pouso exige um merge commit no-ff na branch de integração declarada do repositório,
seguido de gates afetados frescos e evidência de runtime desse estado mesclado. PR
aberto, lane local verde, status mergeable ou deploy de branch de feature nunca
satisfazem o fechamento. Se não existir revisor independente, o fechamento pode
substituir a linha de aprovação só depois que o operador autorizar explicitamente um
merge administrativo; toda outra linha permanece obrigatória e a evidência registra a
aprovação como autorizada pelo operador (`rules/law.md` item 10).

Antes do pouso, a mudança substantiva passa por um revisor de contexto limpo de
$code-review, e a suíte completa roda uma vez sobre o estado combinado de todas as
fatias; vermelho volta a um maker por $dispatch-agent.

O fechamento grava antes de declarar DONE, em qualquer sessão (manual ou Gas City):
a nota de fechamento da Bead com o SHA integrado e a saída decisiva do comando; o
cursor/plano da sessão atualizado; e o checkpoint do projeto mais a próxima Bead no
OpenViking pela integração de memória ativada. Sem OpenViking, registre só a evidência
autorizada em Git/PR/CI e marque a gravação como NOT EXECUTED; nunca fabrique a memória.

O fechamento de review é parte do incremento: use `pr-sheriff` e colete evidência direta
do GitHub para threads de review não resolvidas e checks falhando. Responda cada um com
evidência de runtime e pouse antes de alegar fechamento. Nunca invoque helper removido
ou script Python direto.

Validações de token externo excluídas antes da invocação são registradas como
`NOT EXECUTED` e não bloqueiam o fechamento; nunca são representadas como verdes. Uma
vez invocadas, sua falha crua de credencial ou runtime bloqueia o fechamento
normalmente. Essa exclusão vale só para o workflow indisponível: todo alerta, achado, PR
aberto ou outro resíduo acionável observado independentemente continua bloqueando até
ser corrigido e revalidado frescamente. Nunca rotule trabalho como completo enquanto
lista trabalho pendente. Uma versão quebrada ou incompleta nunca deve ser entregue: o
fechamento precisa de checks verdes no estado entregue, defeitos pré-existentes
incluídos (`rules/law.md` itens 6 e 10).

Ative antes de pousar uma branch de integração: commits de gitlink do superprojeto,
commits só de projeção e qualquer auditoria de fechamento que pouse trabalho de membro
no workspace.

## Auditoria de push-sync de membro antes de commits de gitlink

Use `ai-hub wip status` do workspace para verificar cada membro tocado. Avance o gitlink
do superprojeto só quando o SHA exato do membro estiver publicado na sua branch de
integração. Use o receipt de publicação WIP do membro como evidência.

## Commits só de projeção sob WIP concorrente

Quando outras lanes seguram WIP no mesmo membro, commite arquivos só de projeção (facets
regenerados, templates renderizados, docs gerados) com paths explícitos — nunca
`git add -A` ou `git add .` (`rules/git/gitflow-branch-pr.md`). Stage por path explícito
mantém edições de fonte em voo de outra lane fora do commit de projeção. Se o commit de
projeção não puder ser feito sem varrer WIP desconhecido, pare e coordene em vez de
commitar.

## Nota de regeneração

Cabeçalhos de arquivo gerado leem `@flext-regenerate: make check` sem reconhecimento de
apply: todo verbo roda direto, sem seletor de apply ou guarda de mutação.

## Playbook de merge de PR do superprojeto (lane de release → branch de integração)

- WIP concorrente é mantido (`rules/law.md` item 11). O fechamento não precisa de novo
  worktree de merge e não concede mudança de checkout ou publicação a partir da análise.
- Classes de conflito: (1) submodule/gitlink → OURS quando as pontas de integração são
  mais novas e empurradas; (2) facade gerada `__init__.py` → THEIRS quando a deles é a
  facade pública mais completa; (3) artefatos proibidos de lock/pin → remova do
  resultado mesclado e repare o produtor na mesma mudança. Nunca selecione OURS ou
  THEIRS para artefato banido.
- Todo o resto: decida por arquivo, prefira fix-forward (preserve o trabalho legítimo da
  outra lane), e registre toda resolução.
- Commite com mensagem de merge explícita listando as classes de resolução na lane de
  release e faça push; o hook de commit e o CI de integração validam esse SHA, e a
  branch de integração o recebe só pelo PR revisado (`rules/git/gitflow-branch-pr.md`),
  nunca por push direto.

## Protocolo de lane concorrente (contenção do índice git)

- Uma lane irmã rodando loops de `flext_infra codegen conform` cria `.git/index.lock`
  transitório; é trabalho dessa lane (`rules/law.md` item 11).
- Coordene e serialize mutações de índice com o dono atual; retry só dentro da janela
  limitada acordada. Contenção não seleciona outro worktree.
- Commite só por paths explícitos: gitlinks + projeções estáveis primeiro; deixe
  arquivos que uma lane irmã está reescrevendo ativamente (por exemplo a config tipada
  de dependências ou o `pyproject.toml` gerado) para essa lane, depois verifique e adote
  após o push deles. Um arquivo banido de lock/pin nunca é preservado como WIP
  concorrente; corrija o produtor e remova o artefato.

## Contrato de evidência Beads durante o fechamento

As linhas de evidência exigida em `references/procedure.md` são os critérios de
fechamento, e cada uma carrega seu receipt na Bead: rastreie trabalho recém-descoberto
com `--deps discovered-from:<integration-bead>`.

## Gates de ambiente do runner (fechamento de CI)

- Runners GitHub fazem checkout com 0664 (umask 002), que gates de modo exato rejeitam;
  o template de workflow de CI normaliza modos uma vez após o checkout, antes de
  qualquer gate, e a verificação canônica nunca é enfraquecida.
- Uma falha de gate remota é reproduzida localmente sob o umask do runner antes de ser
  corrigida; só uma falha que casa com o log de CI prova a causa, e um clone sob o umask
  do próprio desenvolvedor não prova nada sobre o runner.
