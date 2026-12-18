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
nunca copiado; um invariante é dito uma vez, no seu dono. Antes de reescrever, confira se o
texto do dono já não foi aplicado e se a projeção foi regenerada: uma correção repetida em
outra sessão indica um dos dois.

Cite decisão do operador só pelas palavras registradas do próprio operador; o resto é não
verificado. Antes de editar, devolva em uma linha a mudança pretendida de→para e as
divergências entre as palavras do operador e os textos vigentes; o que o operador não
confirmou fica como sugestão global para ele decidir. Duas correções atuais que conflitam,
ou uma que mudaria a especificação acordada, recebem uma pergunta precisa com os dois
textos antes de qualquer edição.

Quando nenhum texto que governa está errado, não mude nada.
