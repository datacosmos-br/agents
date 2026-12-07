---
name: dispatch-agent
description: "Delega trabalho limitado a um especialista do roster ativo quando autorizado. USE FOR: operador ou papel pedir delegação e um subagente entregar resultado limitado melhor que a resposta direta. DO NOT USE FOR: resposta direta e limitada, slots livres ou ordem antiga de fan-out."
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","usage:on-demand"]'
---

# dispatch-agent

Delegue só quando o pedido atual do operador ou o papel selecionado autoriza e um
resultado limitado ganha com um especialista no roster atual do cliente ativo. Uma
resposta direta e limitada não lança nada, e slots livres, uma ordem antiga de fan-out ou
um pedido amplo de limpeza não autorizam nada por si.

Um handoff declara um resultado: o objetivo, seu repositório, os paths exatos que o worker
pode escrever, o que deve deixar em paz, a aceitação que deve mostrar, e que compartilha o
codebase e preserva mudanças alheias. Diz o que deve ser verdade, nunca como
(`rules/law.md` 4), e não concede merge, publicação ou escopo além da atribuição.

Selecione um agente pela correspondência material mais forte e declare por quê. Vários
rodam ao mesmo tempo só quando cada um tem seu próprio dono e paths de escrita disjuntos;
leituras podem rodar em paralelo, e um recurso mutável compartilhado (índice, família de
arquivos, cutover, ambiente) tem um escritor por vez. Modelo, tier e provedor vêm do
catálogo atual do runtime ativo, nunca de um roster empacotado, fallback ou nome/preço
fixo.

A mensagem de um worker, uma saída vazia ou um resultado de teste não ligado à sua revisão
exata não prova nada: um resultado só é aceito após ler seu diff e evidência e reexecutar
os gates afetados no estado combinado. Um worker travado ou falho reporta sua negação ou
erro exato, e o dono da falha é corrigido dentro da autorização; tempo decorrido nunca
justifica abandonar a tarefa, trocar de checkout, retry inalterado ou substituto de
ferramenta crua. Uma lane falha permanece falha e nunca é reportada como sucesso parcial.

O pai mantém o objetivo, a conversa com o operador, todo efeito sequenciado (merge,
fechamento de tracker) e o fechamento em si; quando dispatch está indisponível, faz o
trabalho autorizado ele mesmo.
