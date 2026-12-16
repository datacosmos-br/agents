---
name: op-learning
description: "Registra uma correção do operador no dono certo, no escopo declarado e sem generalizar. USE FOR: o operador corrigir um comportamento ou substituir um texto de governança."
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","supersedes:skill:operator-correction-learning","usage:router"]'
---

# Aprendizado de correção do operador

Ative quando o operador corrige comportamento. A correção vincula o escopo declarado e não
concede preferência mais ampla.

Uma correção substitui texto; nunca adiciona cláusula, papel de avaliação ou regra nova.
Encontre o texto que governa o que ela contradiz (regra, skill, ADR, AGENTS, memória ou
plano), reescreva esse texto no seu dono único, e apague todo oposto e toda cópia entregue
obsoleta na mesma mudança. O resultado não é maior que o substituído. As palavras do
operador vivem no tracker e o texto cita a chave (`rules/law.md` 12).

Escreva o resultado geral, nunca o incidente. Um valor mutável é nomeado pelo seu dono,
nunca copiado; um invariante é dito uma vez, no seu dono. Uma correção que se repete em
outra sessão indica que o texto do dono não foi aplicado ou que sua projeção não foi
regenerada: verifique os dois antes de reescrever.

Cite decisão do operador só pelas palavras registradas do próprio operador; o resto é não
verificado. Duas correções atuais que conflitam, ou uma que mudaria a especificação
acordada, recebem uma pergunta precisa com os dois textos antes de qualquer edição.

Quando nenhum texto que governa está errado, não mude nada.
