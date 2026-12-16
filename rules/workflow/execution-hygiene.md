---
description: Execução segura e sem WIP - caminho absoluto em Git de outro repo, bead única por fato, gate vermelho é trabalho, evidência por item em mutação em massa, lane-first e investigação com cadeia causal
capsule_summary: |
  Comande outro repositório com `git -C <caminho absoluto>`: o cwd nunca é seletor.
  Antes de criar item de tracker, busque equivalente em todos os stores alcançáveis;
  item existente é adotado, nunca duplicado. Gate vermelho é trabalho, não relatório:
  repare ou escale com causa medida, e nenhuma fase fecha com gate vermelho. Mutação
  de tracker em mais de cinco itens carrega tabela de evidência por item antes da
  primeira escrita e read-back depois. Lane abre pelo dono (`ai-hub wip`), nunca por
  worktree cru como primeiro passo. Investigação longa só continua enquanto produz
  cadeia causal escrita (sintoma, mecanismo, prova, dono da correção).
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-16","route:both"]'
---

# Higiene de execução

Aplica-se a toda sessão de agente, em qualquer projeto. Vem da reflexão de
2026-12-16 (bead `ag-5943`, proposta registrada em `ag-t2s0`): cada item corrige
um desvio observado na execução real.

- **Caminho absoluto em Git de outro repositório**: comandos que operam em um
  checkout que não é o cwd passam o caminho do dono (`git -C <repo> ...`). O cwd
  nunca é seletor; `git push --delete`/`worktree remove` no repo errado é o
  defeito que isto impede.
- **Bead única por fato**: antes de criar item de tracker, busque equivalente
  (chave e título, via `bd find-duplicates` e busca textual) em todos os stores
  alcançáveis. Item existente é adotado; duplicata criada é fechada nomeando a
  sobrevivente.
- **Gate vermelho é trabalho, não relatório**: um gate vermelho é reparado ou
  escalado com causa medida (comando, cwd, exit, saída decisiva). Nenhuma fase é
  declarada fechada com gate vermelho ou sem o ciclo completo (runtime, gates,
  merge, prova pós-merge).
- **Evidência por item em mutação em massa**: operação de tracker em mais de
  cinco itens carrega a tabela (estado de origem, estado alvo, prova) antes da
  primeira escrita e um read-back depois. O plano inverso fica registrado.
- **Lane-first**: a lane abre pelo dono declarado (`ai-hub wip`); worktree cru
  como primeiro passo é desvio.
- **Investigação com cadeia causal**: investigação longa continua só enquanto
  produz cadeia escrita - sintoma, mecanismo, prova e dono da correção; caso
  contrário é encerrada com o que foi medido.
