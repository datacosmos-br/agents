---
name: focus-recovery
description: "Preserva o plano ativo diante de interrupções, drift de contexto e compactação. USE FOR: pedido novo chegar no meio de um plano, sessão longa arriscar perder o foco, ou drift de contexto e compactação ameaçarem o plano ativo."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","supersedes:skill:context-canary","supersedes:skill:plan-focus-recovery","supersedes:skill:strategic-compact","usage:router"]'
  version: 1.1.0
---

# [S0060] Recuperação de foco do plano

Ative quando um plano de execução está ativo e um novo pedido, correção ou ajuste
externo chega antes do próximo passo completar, quando drift de contexto ou perda por
compactação o ameaça, ou quando uma sessão longa precisa de uma fronteira de contexto
durável. Preserve esta skill como workflow pessoal de agente; nunca a projete como lei
de projeto ou tecnologia.

Antes do desvio, salve um cursor de execução em disco, no plano persistido - não só no
contexto: objetivo, passo atual, próximo passo inacabado, paths sob responsabilidade do
plano, evidência mais recente, gates invalidados pelo novo trabalho, a superfície de
estado compartilhado (bead, lane, PR, tip) e o que foi assumido sem pedido do
operador. Atualize o cursor a cada passo e integre o desvio antes de retomar o passo
salvo. O fluxo completo de ler, gravar e atualizar contexto é o de
`rules/workflow/context-record.md`.
Classifique o pedido recebido uma vez:

- Uma substituição supera o plano anterior; atualize o plano explicitamente.
- Um ajuste exigido vira o menor desvio limitado necessário ao objetivo ativo. Mude
  só seu dono e consumidores exigidos, valide, e satisfaça sua fronteira de pouso
  declarada antes de voltar ao passo salvo. Check falho, review acionável, PR aberto,
  aprovação faltante ou merge pendente mantêm o desvio ativo; reportar esse estado
  não é resultado de desvio.
- Trabalho aditivo não relacionado fica fora do plano ativo a menos que o operador expanda
  o escopo explicitamente. Registre ou faça uma pergunta precisa quando adiar perder uma
  decisão exigida; não comece investigação lateral.

Não transforme um bloqueio local em reparo do repositório inteiro, repita descoberta
cuja evidência do dono ainda é atual, ou trate um defeito adjacente útil como
permissão para mudá-lo. Um desvio herda a autorização ativa; não a amplia. A intenção
mais nova do operador vence o cursor salvo. Entre runtimes, use `plan-handoff`.

Retome só depois de declarar o resultado integrado do desvio, evidência exata, ajuste do
plano, gates invalidados e o próximo comando concreto para o passo restaurado. Corrija
todo resultado vermelho acionável primeiro. Se só resta uma condição externa irredutível
ou nova autoridade, mantenha o cursor e a fase ativos e faça uma pergunta direcionada em
vez de derivar ou retomar trabalho não relacionado.

Contexto é orçamento. Quando o runtime sinaliza uma das três marcas de
contexto, cada uma pede outra coisa: na primeira, congele o
escopo e só pouse o que está aberto; na segunda, termine o item em mão, faça commit do
verificado e devolva a lista do que resta; na terceira, pare onde está, commit só do já
verificado e relatório. O relatório de devolução traz commits, uma linha por gate,
decisões a revisar e, por item restante, arquivos, linhas e decisões aprendidas, para
que nada seja lido duas vezes. Não releia o que já está no contexto; leia arquivo
grande pela faixa que importa.

Três procedimentos de continuidade pertencem a este dono. Leia
[context canary](references/context-canary.md) para detectar cedo drift de
instrução, perda por compactação ou podridão de contexto,
[compaction](references/compaction.md) quando uma sessão longa precisa de fronteira
de contexto durável ou pacote de recuperação, e
[plan execution](references/plan-execution.md) para conduzir um plano longo (épico,
hotfix, bugfix) com gitflow, beads, Gas City e subagentes até o fim, mantendo um handoff
de goal ≤ 4k tokens.
