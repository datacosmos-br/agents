# Procedimento completo do ciclo de fase

## Proibição de transição crítica

Nunca troque para outra tarefa, avance o cursor do plano, faça handoff como completo ou
declare uma fase DONE antes que todo o ciclo aprovado termine (`rules/law.md` item 10).
Testes, um commit, um push, um PR aberto, CI verde ou esforço decorrido são evidência
intermediária, nunca fechamento de fase.

Não divida a alegação proibida em "implementação completa" mais "fase não concluída",
nem
use "resolvido", "entregue", "pronto" ou rótulo equivalente para o mesmo escopo
incompleto. Reporte só o marco preciso evidenciado e a próxima ação exigida enquanto
qualquer linha de fechamento permanecer aberta.

Transição prematura pode entregar comportamento nunca exercitado pela superfície pública
real, abandonar branches e worktrees, omitir mudanças concorrentes, esconder checks
falhos, deixar estado de tracker aberto e fazer fases posteriores dependerem de código
ausente na branch de integração. Trate um skip confirmado como defeito crítico que
bloqueia a entrega.

## Congele o contrato da fase

Na entrada, identifique a unidade de valor limitada, dono canônico, escopo autorizado,
branch de integração configurada, superfície de runtime real, gates nativos, donos de
projeção, gates de segurança e token externo aplicáveis, requisitos de PR, dono do
tracker
e critérios de saída exatos. Registre um workflow de token externo como `NOT EXECUTED`
quando o token falta antes da seleção; não é evidência verde e não bloqueia o ciclo
restante. A invocação direta o torna aplicável. Se algum item for desconhecido, a fase
fica bloqueada até ser resolvida; nunca invente comando, branch, tracker ou registro
substituto.

Trabalho recém-descoberto exigido pelos critérios de saída pertence à fase atual.
Trabalho
não relacionado não expande o escopo em silêncio. Fica fora da fase a menos que o
operador
mude o plano explicitamente.

## Ciclo obrigatório

Complete estes passos em ordem, repetindo evidência invalidada após cada edição:

1. Pesquise código canônico, configuração, documentação, runtime e estado atual do
   repositório. Reproduza o defeito ou estabeleça a baseline pedida.
2. Corrija a causa raiz no dono. Religue todo consumidor e remova caminhos obsoletos de
   fallback, compatibilidade, geração, teste, fixture e documentação.
3. Exercite o comportamento mudado pela sua superfície de runtime pública real na branch
   de trabalho. Mock, smoke test só de import ou check estático é insuficiente.
4. Faça fetch da branch de integração configurada e incorpore seu estado atual pelo
   fluxo
   de merge não destrutivo aprovado pelo repositório. Resolva trabalho concorrente
   semanticamente, depois repita o runtime.
5. Commite o escopo exato da fase, faça push normal e abra ou atualize um PR contra a
   branch de integração configurada. Os hooks de commit e push e o CI de integração no
   head do PR rodam os gates nativos completos aplicáveis do repositório — unidade,
   integração, estático, tipos, build, shell, segurança, geração e ponto fixo de
projeção
   (`rules/workflow/canonical-commands.md`); ferramentas faltando, warnings, skips
dentro
   de workflow invocado, relatórios vazios e scans parciais são vermelhos. Resolva toda
   thread de review e check exigido, obtenha a aprovação independente exigida e mescle
   pela estratégia de merge aprovada. Uma declaração do operador de que não existe
revisor
   independente, junto de autorização explícita de merge administrativo, substitui
aquela
   linha de aprovação e nada mais. Cada check vermelho ou achado acionável de review
   começa outro ciclo de correção no dono, publicação e gates invalidados dentro desta
   mesma fase; nunca termina a fase nem autoriza outra tarefa.
6. Atualize o checkout de integração para o SHA mesclado. Rode o runtime público real e
   os gates de fechamento de novo nesse SHA, não no artefato da branch de feature.
7. Prove zero resíduo da fase: sem código morto ou de compatibilidade, projeção
   obsoleta,
   consumidor/teste não religado, PR aberto, branch/worktree residual, warning
inexplicado
   ou achado exigido não resolvido.
8. Feche o item canônico do tracker com o SHA mesclado e evidência decisiva de
   runtime/gate. Só então o estado da fase pode virar DONE e a próxima tarefa começar.

O mesmo ciclo roda entre cada par de fases do plano e mais uma vez no fim do plano: após
a
última fase, os passos 6–8 se repetem no SHA de integração final para todo o escopo do
plano, e só então o plano é DONE (ordem do operador 2026-11-21).

## Requisito de runtime

A validação de runtime é obrigatória antes dos gates gerais, após mudanças de integração
e
após o merge no SHA de integração. Deve chamar o CLI, API, serviço, daemon ou superfície
de import entregue com entrada representativa e verificar o artefato material ou
transição
de estado. Autenticação, cota, timeout, dependência faltando ou serviço indisponível num
workflow invocado continua falha explícita com exit code diferente de zero; nunca
selecione runtime alternativo ou
declare testes equivalentes. Um runtime de token externo excluído no preflight de
aplicabilidade é reportado como não executado e não fornece evidência de runtime
própria.

## Bloqueio e suspensão

Uma falha comum de gate não é bloqueio externo: pare aquela invocação, corrija a causa
raiz no dono e reexecute a partir do estágio invalidado. Se uma dependência externa
autorizada ou aprovação independente continuar indisponível só após esgotar toda ação
técnica, mantenha a fase ativa, reporte a evidência exata e peça a ação do dono/operador
exigida. O operador pode resolver esse pedido autorizando um merge administrativo;
registre a aprovação como autorizada pelo operador e continue com todo outro gate
intacto. Não troque de tarefa a menos que o operador pause ou reordene a fase
explicitamente.

Quando o tracker canônico está explicitamente suspenso, não o invoque nem crie banco,
tracker ou ledger alternativo. Preserve evidência só em superfícies Git, PR, review,
check
e CI separadamente autorizadas. Mesmo que Git, PR, CI e runtime pós-merge estejam
verdes,
o fechamento do tracker está não resolvido e a fase não é DONE.

Agentes paralelos podem inspecionar ou implementar partes independentes da fase atual,
mas
não avançam o cursor da fase. Suas mudanças e evidência devem ser adotadas, integradas e
revalidadas pelo dono antes do fechamento.

## Declaração de conclusão

O relatório final da fase lista o SHA de integração, comandos de runtime real antes e
depois do merge, todo gate nativo aplicável e exit code, todo workflow de token externo
excluído como `NOT EXECUTED`, evidência de aprovação/merge do PR, checagens de resíduo e
fechamento do tracker. Qualquer linha faltante deve dizer `OPEN` ou `BLOCKED`; nunca use
`DONE`, "completo" ou alegação equivalente de sucesso.
