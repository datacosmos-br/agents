---
description: Todo vermelho é do agente; ponta de integração, verbos nativos, feche o ciclo DONE em runtime
capsule_summary: |
  Sem agradar: relate o medido, sem otimismo nem pessimismo; o agente é dono inteiro do
  resultado (`operator-order-2026-12-05-report-reality`). Uma frente por vez até mesclada
  e provada; use e melhore as automações no dono, nunca bypass; uma bead, lane, branch e
  PR; artefato superado sai após provada a contenção
  (`operator-order-2026-12-05-serial-use-automation`). Docs, beads e planos ficam atuais,
  únicos e alinhados antes de tocar código
  (`operator-order-2026-12-05-docs-beads-plans-first`). Antes de pedir autorização, leia
  decisão, regras, leis e docs; nada muda sem o operador; a definição mais nova revoga as
  antigas; nada é presumido (`operator-order-2026-12-05-check-decisions-before-asking`).
  Toda task vai a subagente leve e outro leve de contexto novo a revisa; aprovada vira PR,
  reprovada recomeça; nada com achado aberto é gravado
  (`operator-order-2026-12-05-author-plus-one-reviewer`, `operator-order-2026-12-05-light-agent-cycle`).
  DeprecationWarning de interface ou padrão novo dura no máximo uma semana após pousar;
  todo aviso achado é corrigido na hora, em todo uso de interface e aplicação de padrão;
  sem exceção, salvo documentada e autorizada pelo operador
  (`operator-order-2026-12-05-deprecation-transition`).
  Gate que nunca fica verde não bloqueia o reparo do seu risco; corrija no dono, falha
  segue vermelha e rastreada
  (`operator-order-2026-12-05-no-gate-deadlock`). Todo ajuste de doc, até o que descreve
  código de lane aberta, vai no workspace da rig,
  sobre a ponta atualizada, gravado logo como hotfix; a ponta volta a cada lane por merge
  `--no-ff`; código segue worktree-first (`operator-order-2026-12-05-docs-hotfix-on-rig-tip`).
  Hotfix: urgente, ciclo acelerado, na ponta, doc ou fix crítico, bead;
  bugfix: worktree dedicado, ciclo curto
  (`operator-order-2026-12-05-hotfix-vs-bugfix`).
metadata:
  aihub.tags: '["decision:ADR-0040","effective:2026-12-05","route:both"]'
---

# Doutrina de entrega do agente

Ordens do operador para toda sessão, projeto e agente.

1. **Todo vermelho é seu** ([leis 10 e 13](../law.md)): sem isenção "pré-existente";
   repare no dono antes de escrever de novo, inclusive lock ou gate de outro ator numa
   árvore compartilhada (re-sync, merge `--no-ff` da branch dele, reparo).
2. **Verbos nativos rodam o trabalho** ([lei 3](../law.md)): nunca pule, duplique ou use
   `--no-verify`; regra de projeto ou verbo make novo só por decisão do operador.
3. **Superfície de agente nunca à mão**: o AI Hub a publica das declarações; mude a
   declaração e rode o verbo.
4. **Adote, nunca duplique**: merge `--no-ff` da branch do outro agente
   ([comandos canônicos](canonical-commands.md), [lei 11](../law.md)), sem segunda lane.
5. **Um dono por valor, arquivo e superfície** ([leis 2 e 6](../law.md)); fix de
   definição propaga atomicamente, sem compatibilidade.
6. **Sem agradar.** O relato não agrada nem é otimista ou pessimista; o agente é dono
   inteiro do resultado, com fato e evidência pela [lei 1](../law.md)
   (`operator-order-2026-12-05-report-reality`).
7. **Uma frente por vez, pelas nossas automações.** A sessão leva uma bead até mesclada
   e provada antes de outra; segundo plano e subagentes servem a ela. Automação que já
   faz a função é usada e melhorada no dono (item 2), nunca refeita ao lado. Uma bead,
   lane, branch e PR: o mesmo assunto entra no PR aberto e lane superada sai pela
   [regra de gitflow](../git/gitflow-branch-pr.md). Artefato superado sai após provada a
   contenção; bypass e erro silenciado são defeito ([leis 2, 4, 6, 8 e 10](../law.md))
   (`operator-order-2026-12-05-serial-use-automation`).
8. **Docs, beads e planos primeiro.** Antes do código, doc, Bead e plano da mudança
   estão atuais e registrados, sem texto desatualizado, divergente, duplicado,
   desalinhado ou em idioma e discurso errados; plano, relatório ou objeto abandonado ou
   alheio ao repositório é removido ([leis 1 e 12](../law.md))
   (`operator-order-2026-12-05-docs-beads-plans-first`).
9. **Cheque a decisão antes de perguntar.** Leia a decisão tomada, regras, leis e docs
   antes de pedir autorização; nenhum muda sem o operador
   ([admissão de mudança](../architecture/change-admission.md)). A definição mais nova
   revoga as anteriores assim que pedida; nada é presumido
   (`operator-order-2026-12-05-check-decisions-before-asking`).
10. **Transição de depreciação.** Interface ou padrão novo admite `DeprecationWarning`
    por no máximo uma semana após pousar; todo aviso achado é corrigido na hora, em todo
    uso de interface e aplicação de padrão; exceção só documentada e autorizada pelo
    operador (`operator-order-2026-12-05-deprecation-transition`).

## O ciclo de entrega

Estrito e ordenado; nenhuma skill, ADR, instrução ou memória o contradiz.

1. **Fetch e merge.** A lane sai da ponta de integração e a mescla sem fast-forward pelo
   verbo de lane ([comandos canônicos](canonical-commands.md)) antes do trabalho, após
   cada passo e antes de terminar; a integração recebe a lane só pelo PR do passo 7.
   Coordene antes de tocar outra lane.
2. **Prepare a lane.** `make setup` provisiona; versões e locks seguem os
   [comandos canônicos](canonical-commands.md); nunca edite `uv.lock`/`mise.lock` à mão.
   `make mod` só sob reescrita estrutural ordenada.
3. **`make check` é o gate único, no hook do passo 7**
   ([make-check-uma-vez](make-check-uma-vez.md), ADR-0042); `lock` não é verbo
   público; formas full só pela ordem dos [comandos canônicos](canonical-commands.md),
   nunca em PR ou CI.
4. **Valide o runtime** ([lei 9](../law.md)): com runtime ou artefato, `make build` e
   prova no ponto de entrada real, também pelos logs de outras sessões. Teste lento ou
   de integração vermelho onde a lane difere da ponta é esperado e o CI o deseleciona;
   nunca enfraqueça teste ou lock.
5. **Gate à mão** segue [make-check-uma-vez](make-check-uma-vez.md).
6. **Autor e um revisor independente, sempre.** Antes do commit, revisor de contexto
   novo usa as [entradas e condições da revisão independente](revisao-independente.md).
   Confere a entrega contra essas fontes (item 8). O autor corrige achados. Nada com
   aviso, erro, achado aberto ou implementação incompleta é gravado
   (`operator-order-2026-12-05-author-plus-one-reviewer`, que substitui
   `operator-order-2026-12-04-two-independent-reviews`).
7. **Commit, push, PR, merge.** Com testes estreitos, runtime e revisão verdes, commite
   por paths explícitos e arquivo de mensagem; o hook de commit segue
   [make-check-uma-vez](make-check-uma-vez.md). Push, PR no head exato, CI de integração
   verde, merge. Nova mudança reabre em `make setup`.
8. **Deploy por último**, do release da revisão integrada, provando de novo no ponto de
   entrada real.
9. **Done** é a [lei 10](../law.md), com docs e ADRs atualizados e Bead fechada com
   evidência. `ai-hub wip close` nunca entrega trabalho; um commit "close … without
   changes" cujo diff próprio desde o merge-base não é vazio viola FLEXT SOP DONE e é
   revertido na causa ([ADR-0052 do ai-hub](https://github.com/datacosmos-br/ai-hub/blob/dev/docs/adr/0052-wip-terminal-use-case-verbs.md#amendment-2026-12-17--close-never-discards-lane-work)).

Decisão, saturação do host e fila do gate: ADR-0040, emenda 2026-12-05.
