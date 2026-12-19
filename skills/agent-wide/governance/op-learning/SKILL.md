---
name: op-learning
description: "Registra uma correção do operador no dono certo, no escopo declarado e sem generalizar. USE FOR: o operador corrigir um comportamento ou substituir um texto de governança."
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","supersedes:skill:operator-correction-learning","usage:router"]'
---

# [S0009] Aprendizado de correção do operador

Ative quando o operador corrige comportamento. A correção vincula o escopo declarado e não
concede preferência mais ampla.

Uma correção substitui texto; nunca adiciona cláusula, papel de avaliação ou regra nova.
Antes de editar, anuncie de que para o que (atual → proposto), confirme as divergências
entre as palavras do operador e os textos vigentes e apresente as sugestões de aplicação
global; a resposta do operador é a última instância de desempate. Encontre o texto que
governa o que ela contradiz (regra, skill, ADR, AGENTS, memória ou plano), reescreva no
dono único e apague todo oposto e cópia obsoleta na mesma mudança; o resultado não é
maior que o substituído. As palavras do operador vivem no tracker e o texto cita a
chave (`rules/law.md` 12).

Escreva o resultado geral, nunca o incidente. Um valor mutável é nomeado pelo seu dono,
nunca copiado; um invariante é dito uma vez, no seu dono. Antes de reescrever, confira se o
texto do dono já não foi aplicado e se a projeção foi regenerada: uma correção repetida em
outra sessão indica um dos dois.

Cite decisão do operador só pelas palavras registradas do próprio operador; o resto é não
verificado. Antes de editar, devolva em uma linha a mudança pretendida de→para e as
divergências entre as palavras do operador e os textos vigentes; o que o operador não
confirmou fica como sugestão de uso global, pendente da confirmação dele e sem aplicação
fora do escopo declarado. Duas correções atuais que conflitam,
ou uma que mudaria a especificação acordada, recebem uma pergunta precisa com os dois
textos antes de qualquer edição.

Antes de editar regra, confirme a mudança pretendida de X para Y, as divergências e a
aplicação global; sem confirmação, não edite. A correção é aplicada em todas as fontes na
mesma rodada - regra, skill, comando, ADR, config, projeção, memória e página do tema,
quando disponíveis (existir no repositório ou a ferramenta estar acessível; a fonte pulada
é reportada com o motivo); nenhuma fica para depois.

Quando nenhum texto que governa está errado, não mude nada.
