---
description: Execução segura e sem WIP - checkout do dono como diretório de trabalho, bead única no tracker selecionado, gate vermelho é trabalho, evidência por item em mutação em massa, lane-first e investigação com cadeia causal
capsule_summary: |
  Um comando que opera em outro repositório declara a worktree do dono como
  diretório de trabalho da invocação: o cwd nunca é seletor. Antes de criar item de
  tracker, busque equivalente no tracker selecionado; item existente é adotado,
  nunca duplicado. Gate vermelho é trabalho: repare ou escale com causa medida, e
  nenhuma fase fecha com gate vermelho. Mutação de tracker em mais de cinco itens
  carrega tabela de evidência por item antes da primeira escrita e read-back depois.
  Lane abre pelo dono de lane disponível no projeto. Investigação longa só continua
  enquanto produz cadeia causal escrita (sintoma, mecanismo, prova, dono da
  correção). Hooks vinculam até o reparo no dono.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-16","route:both"]'
---

# [R0028] Higiene de execução

Aplica-se a toda sessão de agente, em qualquer projeto. Vem da reflexão de
2026-12-16 (bead `ag-5943`, proposta registrada em `ag-t2s0`): cada item corrige
um desvio observado na execução real.

- **Checkout do dono como diretório de trabalho**: um comando que opera em outro
  repositório declara a worktree desse dono como diretório de trabalho da
  invocação (`workdir`/equivalente do harness); nunca `cd` no comando nem o cwd
  herdado da sessão (regra worktree-cwd-only, `canonical-commands.md`). O cwd
  nunca é seletor: `git push --delete`/`worktree remove` no repo errado é o
  defeito que isto impede.
- **Bead única por fato**: antes de criar item de tracker, busque equivalente
  (chave e título, via `find-duplicates` e busca textual) **no tracker
  selecionado** do trabalho, nunca sondando stores não selecionados
  (`beads-traceability.md`). Item existente é adotado; duplicata criada é
  fechada nomeando a sobrevivente.
- **Gate vermelho é trabalho, não relatório**: um gate vermelho é reparado ou
  escalado com causa medida (comando, cwd, exit, saída decisiva). Nenhuma fase é
  declarada fechada com gate vermelho ou sem o ciclo completo (runtime, gates,
  merge, prova pós-merge).
- **Evidência por item em mutação em massa**: operação de tracker em mais de
  cinco itens carrega a tabela (estado de origem, estado alvo, prova) antes da
  primeira escrita e um read-back depois. O plano inverso fica registrado.
- **Lane-first**: a lane abre pelo dono de lane disponível no projeto (o
  gerenciador de WIP quando há tracker selecionado; senão o dono Git declarado,
  ex. `git worktree add`). Um worktree cru como primeiro passo, quando o dono de
  lane existe, é desvio.
- **Investigação com cadeia causal**: investigação longa continua só enquanto
  produz cadeia escrita - sintoma, mecanismo, prova e dono da correção; caso
  contrário é encerrada com o que foi medido.
- **Hooks vinculam até o reparo no dono**: cumpra o hook no turno, mesmo errado, sem
  pular ou contornar; a recusa é respondida no dono.
- **Concessão exclusiva**: peça ao operador uma vez com evidência e prossiga no
  desbloqueado.
- **Sem adiamento**: cada item aberto termina no ciclo (corrigido, publicado,
  integrado) ou fica durável com cursor e próximo comando exato; "fica para depois"
  sem cursor é violação.
- **Propriedade não é desculpa**: "é de outro" ou "é do operador" se resolve
  mensageiando e registrando; adotar lane alheia exige prova de dona parada, posse
  transferida no tracker selecionado, ou registrada no PR conforme a exceção sem
  tracker, e WIP preservado no forge
  ([lane-collision](../coordination/lane-collision.md) §3); só bloqueio vivo
  comprovado para aquele ponto.
