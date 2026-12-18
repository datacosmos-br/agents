---
name: fix-forward
description: "Adota trabalho concorrente e PRs de lanes sobrepostas corrigindo para frente, sem rollback. USE FOR: WIP, branch ou PR de outro ator no mesmo escopo, ou um gate vermelho herdado. DO NOT USE FOR: lane própria sem sobreposição (segue o ciclo normal da lane), ou conflito de autoridade que exige pergunta exata ao operador."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:fix-forward-collaboration","usage:router"]'
---

# [S0002] Colaboração fix-forward

Ao adotar o trabalho de PR de uma lane sobreposta, inventarie primeiro suas threads de
review não resolvidas e checks falhando com `pr-sheriff`, usando resolução de forge do
AI Hub e evidência direta do GitHub, e responda a partir da árvore combinada, não da
visão velha de qualquer lane. Ative quando o trabalho sobrepõe outro agente ou lane, a
integração avançou, ou um rollback, stash, reset, revert, rebase, force-push ou
substituição de arquivo inteiro é proposto.

Aplique `rules/law.md` item 11 e siga o
[procedimento de sincronização](references/procedure.md): adote o estado atual completo
independentemente de proveniência ou idade, mantenha trabalho compatível, integre à
frente pela lane declarada e revalide o resultado combinado. Árvore limpa ou silenciosa
nunca é pré-condição, e só o staging e os locks não publicados desta invocação podem ser
removidos.

Se duas intenções atuais evidenciadas não podem coexistir sob a autoridade ativa, pare
antes do efeito conflitante e pergunte ao operador uma pergunta exata. Nunca classifique
sobreposição comum, divergência, gate falho ou trabalho de merge exigido como conflito
grave.

Alinhe uma lane integrando a branch de integração declarada com `git merge --no-ff`.
Adote o trabalho de outra lane pela doutrina de entrega
(`rules/workflow/agent-delivery-doctrine.md`), item 4, após cumprir posse e preservação
do WIP da lane doadora em `rules/coordination/lane-collision.md`; o fechamento da lane
encerra o ciclo (item 7: merge-null provado quando superado, branch só apagada após
integração, bead anotada com a evidência). Só rebase, force-push e reescrita ou
substituição de branch (replay que reescreve o histórico compartilhado) são proibidos para
trabalho compartilhado (`rules/law.md` item 11); destroem o histórico de merge que prova
qual estado de integração foi validado.
