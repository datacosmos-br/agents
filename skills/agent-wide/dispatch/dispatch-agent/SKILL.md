---
name: dispatch-agent
description: "Delega uma entrega delimitada a um especialista ativo. USE FOR: delegação autorizada pelo pedido ou papel atual com ganho concreto. DO NOT USE FOR: resposta direta, slots livres ou autorização antiga."
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","usage:on-demand"]'
---

# Delegar trabalho

1. Confirme o pedido ou papel que autoriza delegar. Explique o ganho e a confiança na
   correspondência com o especialista mais adequado do catálogo ativo. Uma limpeza
   ampla por si só não autoriza delegação. Selecione modelo, classe e provedor só no
   catálogo do runtime ativo. Nunca use roster empacotado, fallback, nome ou preço
   fixo. Sem delegação disponível, execute pessoalmente o escopo autorizado.
2. Paralelize leituras independentes. Escritas simultâneas exigem responsáveis e
   checkouts distintos e caminhos disjuntos. Mesmo com arquivos disjuntos, serialize
   o acesso a todo recurso mutável compartilhado, incluindo banco de dados, índice,
   conjunto gerado, ambiente e transição. Passe a evidência aceita antes de iniciar
   o trabalho dependente.
3. Inclua em cada handoff objetivo, repositório, checkout exato, branch, revisão, caminhos
   graváveis ou somente leitura, exclusões, resultado esperado e prova de aceite. Identifique
   quem integra e em que ordem. Preserve o trabalho concorrente. Atribua resultados
   sem prescrever implementação, ampliar permissões ou delegar publicação e merge.
4. Confira o diff, as fontes e os resultados na revisão informada. Uma mensagem, saída
   vazia ou teste de outra revisão não basta. Revalide o conjunto integrado nos gates
   afetados com `$verification-loop`.
5. Diante de falha, registre a negação ou o erro literal, o estado dos arquivos e o
   último resultado verificável. Corrija a causa no dono autorizado. Tempo decorrido
   não justifica abandono, troca de checkout, repetição idêntica ou ferramenta
   substituta. Mantenha a falha visível até nova prova.

Dimensione antes de enviar: um item ou um cluster de achados por handoff; divida se lista
mais de três entregas, espera mais de um commit ou manda ler um documento inteiro — o pai
cita os trechos necessários e passa ponteiros (`path:linha`, SHA), nunca colagens.
Orçamento do plano: goal <= 4k, uma fase por subagente e o bead como estado durável
(fase, evidência, cursor, pendências); o handoff aponta para o bead e não repete o plano
inteiro. O
handoff termina com um gate por resultado exigido, na forma
`G<n> <resultado> — CHECK: <comando> — EXPECT: <token>`; toda correção dita fixada por
teste ganha o gate negativo de $verification-loop. O último gate do worker é o teste
estreito da mudança; a suíte longa é do pai. Um gate que não pode falhar não prova nada.

## Fatia de plano

Uma fase de plano é um handoff: uma fatia observável por subagente, com caminhos
graváveis explícitos e um gate por resultado exigido. O pai mantém o objetivo (cursor
de até 4k tokens), review, merge e fechamento; o worker devolve decisão, SHA, prova e
pendência ao bead (`$wip-beads`). A ordem das fases é de `$anti-phase-skip`.

Entre os tiers do catálogo do runtime, escolha o mais barato que consegue o resultado:
localizar e extrair ficam no mais baixo, edição mecânica totalmente especificada num
intermediário, e desenho, segurança, ciclo de vida de processo e o que aparta ou restaura
trabalho no mais alto; um maker barato ainda recebe revisor do mais alto. Não delegue
abaixo da linha de overhead: mudança menor que o prompt necessário para entregá-la é
feita direto.

A revisão segue $code-review. Após duas falhas nos gates, não treine nem retome o
worker. Passe a tarefa e as evidências a um agente novo um tier acima ou, no tier
mais alto, ao pai. O relatório do worker traz commits, uma linha por gate, decisões
a revisar, pendências e o que aprendeu.

O coordenador mantém o objetivo, a conversa com o operador, os efeitos em sequência
e o fechamento, inclusive merge e tracker quando autorizados.
