---
description: Toda tarefa roteia antes da primeira ação para a skill de processo que a governa, refinando o pedido e fechando em estilo caveman
capsule_summary: |
  Antes da primeira ação, roteie: pedido vago ou amplo passa por `prompt-enhancer`
  (objetivo, escopo, aceite, uma pergunta só se necessário); construir algo novo passa
  por `superpowers:brainstorming` e `superpowers:writing-plans`; código novo segue
  `superpowers:test-driven-development`; falha segue `superpowers:systematic-debugging`;
  nenhuma alegação de pronto sem `superpowers:verification-before-completion`; publicar
  segue branch → PR → revisão → merge pela regra gitflow. Toda
  saída ao operador fecha em `caveman`. Skill ausente no provedor não bloqueia: aplique
  o procedimento do catálogo equivalente.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:both"]'
---

# Roteamento de skills

Delta da [lei](../law.md): uma tarefa escolhe sua skill de processo antes de qualquer
efeito, e as skills de implementação vêm depois. A ordem é fixa:

| Situação | Skill de processo | Equivalente no catálogo |
| --- | --- | --- |
| Pedido vago, amplo ou multi-objetivo | `prompt-enhancer` | — |
| Construir ou mudar comportamento | `superpowers:brainstorming`, depois `superpowers:writing-plans` | `grilling`, `focus-recovery` |
| Código novo ou corrigido | `superpowers:test-driven-development` | `tdd-workflow` |
| Bug, gate vermelho, falha | `superpowers:systematic-debugging` | `fail-fast` |
| Alegar pronto, verde ou resolvido | `superpowers:verification-before-completion` | `verification-loop` |
| Publicar e aterrissar | `superpowers:requesting-code-review`, depois `superpowers:finishing-a-development-branch` | `pr-sheriff` |
| Toda saída ao operador | `caveman` | — |

Superpowers é processo, não autoridade: operador, lei e regras do projeto prevalecem
sobre o texto de qualquer skill externa. Onde o provedor não instala Superpowers, o
equivalente do catálogo é o caminho único; não há fallback entre os dois na mesma tarefa.

O ciclo de entrega (branch, PR, revisão, merge no head verde) é da
[regra de branch e PR](../git/gitflow-branch-pr.md); esta tabela só escolhe a skill.
