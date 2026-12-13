---
name: dispatch-agent
description: "Delega uma entrega delimitada a um especialista ativo. USE FOR: delegação autorizada pelo pedido ou papel atual com ganho concreto. DO NOT USE FOR: resposta direta, slots livres ou autorização antiga."
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","usage:on-demand"]'
---

# Delegar trabalho

1. Confirme o pedido ou papel que autoriza delegar. Explique o ganho e a confiança na
   correspondência com o especialista mais adequado do catálogo ativo. Uma limpeza
   ampla por si só não autoriza delegação. Use o catálogo atual para modelo, classe e
   provedor. Se a delegação estiver indisponível, execute pessoalmente o escopo autorizado.
2. Faça leituras independentes em paralelo. Escritas simultâneas exigem responsáveis
   distintos e caminhos de escrita disjuntos, mesmo em checkouts separados. Ordene
   os escritores do mesmo índice, conjunto gerado, ambiente ou transição. Se um
   resultado depende do outro, passe a evidência aceita antes de iniciar o dependente.
3. Entregue a cada agente o objetivo, repositório, branch e revisão, caminhos graváveis
   ou somente leitura, exclusões, resultado esperado e prova de aceite. Identifique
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
cita os trechos necessários e passa ponteiros (`path:linha`, SHA), nunca colagens. O
handoff termina com um gate por resultado exigido, na forma
`G<n> <resultado> — CHECK: <comando> — EXPECT: <token>`; toda correção dita fixada por
teste ganha o gate negativo de $verification-loop. O último gate do worker é o teste
estreito da mudança; a suíte longa é do pai. Um gate que não pode falhar não prova nada.

Entre os tiers do catálogo do runtime, escolha o mais barato que consegue o resultado:
localizar e extrair ficam no mais baixo, edição mecânica totalmente especificada num
intermediário, e desenho, segurança, ciclo de vida de processo e o que aparta ou restaura
trabalho no mais alto; um maker barato ainda recebe revisor do mais alto. Não delegue
abaixo da linha de overhead: mudança menor que o prompt necessário para entregá-la é
feita direto.

Makers paralelos nunca compartilham checkout. Revisão segue $code-review. Um worker
que falha seus gates duas vezes não é treinado nem retomado: a tarefa vai a um agente novo
de tier acima, com o que o relatório anterior aprendeu, e no tier mais alto volta ao pai. O relatório do worker traz commits, uma linha por gate, decisões a revisar e o que
resta com o aprendido.

O coordenador mantém o objetivo, a conversa com o operador, os efeitos em sequência
e o fechamento, inclusive merge e tracker quando autorizados.
