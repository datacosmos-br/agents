---
description: Todo vermelho é do agente; ponta de integração, verbos nativos, feche o ciclo DONE em runtime
metadata:
  aihub.tags: '["decision:ADR-0040","effective:2026-11-24","route:both"]'
---

# Doutrina de entrega do agente

Ordens do operador, para toda sessão, projeto e agente.

1. **Todo vermelho é seu.** Um verbo `make`, hook, check de CI ou gate falhando é defeito
   na mudança que você fez; não existe isenção "pré-existente". Repare no seu dono antes
   de escrever de novo: uma árvore cujo `make check` não passa não é commitável. Lock
   dessincronizado ou gate vermelho de outro ator numa árvore compartilhada é corrigido à
   frente (re-sync, cherry-pick -x, reparar o arquivo que falha), nunca motivo para parar
   antes do DONE. O ambiente e o upstream nunca são suspeitos ([lei 13](../law.md)).
2. **Verbos nativos rodam o trabalho.** Os verbos Make e CLI declarados pelo projeto são
   donos dos seus passos. Nunca pule um, nunca adicione um segundo caminho ao lado dele,
   nunca `--no-verify`, e nunca mude regra de projeto ou adicione verbo make sem decisão
   do operador.
3. **Nenhuma superfície de agente é tocada à mão.** Configuração de agente, hooks,
   entradas MCP, skills e política são publicadas pelo AI Hub a partir das suas
   declarações; edição manual ou comando manual de agente é defeito: mude a declaração e
   rode o verbo.
4. **Adote, nunca duplique.** Trabalho de outro agente é tomado com `git cherry-pick -x`
   da branch dele. Nunca o resete, stashe, rebase, descarte ou force-push, e nunca abra
   uma segunda lane para o mesmo trabalho.
5. **Um dono por valor, arquivo e superfície.** Leia e repare no dono; uma cópia é
   defeito. Um fix de definição propaga atomicamente a todo usuário, nunca por código de
   compatibilidade.

## O ciclo de entrega

Estrito e ordenado; nenhuma skill, ADR, instrução de projeto ou memória pode contradizê-lo.

1. **Fetch e merge.** Trabalhe numa branch cortada da ponta de integração. `git fetch` a
   branch de integração e `git merge --no-ff` nela para a lane antes de qualquer trabalho
   e de novo antes de terminar, e de novo após cada passo concluído para a lane nunca
   ficar atrás; a branch de integração recebe a lane só pelo PR do passo 7. A branch de
   integração só recebe merges: uma lane, uma branch, um PR, e coordene antes de tocar
   outra lane.
2. **Prepare a lane.** `make setup` provisiona a lane. `make upg` é o único escritor de
   versões e locks e sempre resolve a ponta integrada mais nova; nunca edite
   `uv.lock`/`mise.lock` à mão — em conflito de lock tome o lado da integração e deixe
   `make upg` re-resolver. `make mod` roda só quando uma reescrita estrutural é ordenada.
3. **`make check` é o gate único** (ADR-0042, FLEXT ADR-038). Fora do CI ele primeiro
   converge gen → fix → fmt até um ponto fixo (no máximo cinco passadas), depois roda os
   gates somente-leitura; no CI (`GITHUB_ACTIONS`) ele não converge nada e falha em
   qualquer byte que mudaria. `gen`, `fix`, `fmt`, `lock` e `ci` não são verbos públicos.
   Rode as linhas de hook e CI declaradas pelo contrato de gates do repositório
   ([comandos canônicos](canonical-commands.md)). `check-full` roda só por ordem do
   operador; nenhuma forma full roda em PR ou CI. O gate de check declarado pelo
   repositório roda **uma vez** por fatia, no seu fecho (a execução do hook de commit é
   essa execução, então commite sem nada não staged: o hook então valida exatamente o
   candidato commitado): nunca duas vezes e nunca "até não haver diff". FLEXT:
   `make check` converge localmente, `make lints` é o verbo rápido entre edições,
   `make tests-full` é a limpeza e baseline fria do Testmon da qual `make tests` seleciona
   incrementalmente. Repos próprios não-FLEXT: `make check` e `make test`. Forks mantêm os
   gates do upstream. Um plano, prompt, skill ou bead que peça um segundo check é
   corrigido no seu dono (`operator-order-2026-12-02-check-once-lints-fast`).
4. **Valide o runtime.** Quando a fatia entrega runtime ou artefatos, `make build` e prove
   o comportamento no seu ponto de entrada real, também pelos logs de outras sessões. Um teste
   lento ou de integração vermelho numa lane é esperado onde a lane difere da ponta de
   integração; o CI o deseleciona — nunca enfraqueça o teste ou o lock para ficar verde.
5. **Não rode à mão** um gate "por via das dúvidas": `make check`, o hook e o CI são esse
   gate.
6. **Dupla validação independente, sempre.** Todo código é validado por dois agentes
   além do autor, cada um com review independente e rigoroso, antes do commit. O
   revisor recebe a spec e o diff, nunca o raciocínio do autor, e ele mesmo lê a Bead,
   a documentação e os ADRs para conferir o entregue contra eles; por isso Bead, docs e
   ADRs são alinhados antes da implementação. Todo comentário de PR, inclusive os
   resolvidos, é reavaliado; o que ainda vale é corrigido no dono ([lei 6](../law.md)).
   Nada com aviso, erro, achado de review aberto ou implementação incompleta é gravado
   (`operator-order-2026-12-04-two-independent-reviews`).
7. **Commit, push, PR, merge.** Commite só após o ciclo verde, com paths explícitos de um
   arquivo de mensagem, faça push, abra um PR no head exato, passe o CI de integração
   exigido, mescle na branch de integração. Uma nova mudança reabre o ciclo em
   `make setup`.
8. **Deploy por último**, do release publicado da revisão integrada, e prove o
   comportamento de novo no seu ponto de entrada real.
9. **Done** segue a [lei 10](../law.md): a funcionalidade acordada mesclada na ponta de
   integração, CI verde e provada em runtime; docs e ADRs atualizados e a Bead fechada com
   a evidência. DONE é obrigatório e nada desculpa parar antes: um bloqueio é removido na
   sua causa raiz (fix-forward dentro da [lei 11](../law.md)), nunca motivo para
   permanecer em andamento; só o que apenas o operador pode conceder pausa o turno.

**Saturação do host é defeito do agente**: código ineficiente ou validação além do que a
mudança toca. **A fila do gate.** Um verbo que se admite no gate do host espera na sua
fila FIFO e a sessão espera com ele; burlar, furar, cancelar ou ampliar é proibido. Carga
do host segura só as formas full (`check-full`, `tests-full`, `mod-full`), que são
diagnóstico e nunca gate de PR ou CI; todo outro verbo roda em qualquer carga, e a
ausência deles nunca bloqueia CI.
