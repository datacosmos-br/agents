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

Dimensione antes de enviar: um item ou um cluster de achados por handoff; divida se lista
mais de três entregas, espera mais de um commit ou manda ler um documento inteiro — o pai
cita os trechos necessários e passa ponteiros (`path:linha`, SHA), nunca colagens. O
handoff termina com um gate por resultado exigido, na forma
`G<n> <resultado> — CHECK: <comando> — EXPECT: <token>`; toda correção dita fixada por
teste ganha o gate negativo (aparte a correção como patch contra a base, o teste falha,
restaure). O último gate do worker é o teste estreito da mudança; a suíte longa fica para
uma execução única do pai no fecho. Um gate que não pode falhar não prova nada.

Escolha o tier mais barato que consegue o resultado: localizar e extrair vão ao tier de
leitura, edição mecânica totalmente especificada ao tier médio, e desenho, segurança,
ciclo de vida de processo e o que aparta ou restaura trabalho ficam no topo; um maker
barato ainda recebe revisor de topo. Não delegue abaixo da linha de overhead: mudança
menor que o prompt necessário para entregá-la é feita direto. Leituras e checagens
independentes saem juntas numa resposta.

Makers paralelos nunca compartilham checkout. Revisão vai a um agente de contexto limpo
que recebe só a especificação e o diff, nunca o plano ou o raciocínio do maker. Um worker
que falha seus gates duas vezes não é treinado nem retomado: a tarefa vai a um agente novo
de tier acima, com o que o relatório anterior aprendeu; cada rodada de revisão usa agente
novo. O relatório do worker traz commits, uma linha por gate, decisões a revisar e o que
resta com o aprendido.

O pai mantém o objetivo, a conversa com o operador, todo efeito sequenciado (merge,
fechamento de tracker) e o fechamento em si; quando dispatch está indisponível, faz o
trabalho autorizado ele mesmo.
