---
description: Todo vermelho é do agente; ponta de integração, verbos nativos, feche o ciclo DONE em runtime
metadata:
  aihub.tags: '["decision:ADR-0040","effective:2026-11-24","route:both"]'
---

# Doutrina de entrega do agente

Ordens do operador de 2026-11-23, 2026-11-24 e 2026-11-25, para toda sessão, projeto e agente.

1. **Todo vermelho é seu.** Um verbo `make`, hook, check de CI ou gate falhando é defeito
   na mudança que você fez; não existe isenção "pré-existente". Repare no seu dono antes
   de escrever de novo: um commit cujo hook `make check` falha não é gravado. Lock
   dessincronizado ou gate vermelho de outro ator numa árvore compartilhada é corrigido à
   frente (re-sync, merge `--no-ff` da branch dele (item 4), reparar o arquivo que falha),
   nunca motivo para parar antes do DONE. O ambiente e o upstream nunca são suspeitos
   ([lei 13](../law.md)).
2. **Verbos nativos rodam o trabalho.** Os verbos Make e CLI declarados pelo projeto são
   donos dos seus passos. Nunca pule um, nunca adicione um segundo caminho ao lado dele,
   nunca `--no-verify`, e nunca mude regra de projeto ou adicione verbo make sem decisão
   do operador.
3. **Nenhuma superfície de agente é tocada à mão.** Configuração de agente, hooks,
   entradas MCP, skills e política são publicadas pelo AI Hub a partir das suas
   declarações; edição manual ou comando manual de agente é defeito: mude a declaração e
   rode o verbo.
4. **Adote, nunca duplique.** Trabalho de outro agente é adotado com merge `--no-ff` da
   branch dele, pelo subverbo `ai-hub wip` ou direto conforme
   [comandos canônicos](canonical-commands.md). Nunca o resete, stashe, rebase, descarte
   ou force-push, e nunca abra uma segunda lane para o mesmo trabalho.
5. **Um dono por valor, arquivo e superfície.** Leia e repare no dono; uma cópia é
   defeito. Um fix de definição propaga atomicamente a todo usuário, nunca por código de
   compatibilidade.

## O ciclo de entrega

Estrito e ordenado; nenhuma skill, ADR, instrução de projeto ou memória pode contradizê-lo.

1. **Fetch e merge.** Trabalhe numa branch cortada da ponta de integração. Busque a
   branch de integração e mescle-a sem fast-forward na lane, pelo subverbo `ai-hub wip`
   ou direto conforme [comandos canônicos](canonical-commands.md), antes de qualquer
   trabalho e de novo antes de terminar, e de novo após cada passo concluído para a lane
   nunca ficar atrás; a branch de integração recebe a lane só pelo PR do passo 6. A
   branch de integração só recebe merges: uma lane, uma branch, um PR, e coordene antes de tocar
   outra lane.
2. **Prepare a lane.** `make setup` provisiona a lane. `make upg` é o único escritor de
   versões e locks e sempre resolve a ponta integrada mais nova; nunca edite
   `uv.lock`/`mise.lock` à mão — em conflito de lock tome o lado da integração e deixe
   `make upg` re-resolver. `make mod` roda só quando uma reescrita estrutural é ordenada.
3. **`make check` é o gate único e roda no hook de commit do passo 6**
   ([make-check-uma-vez](make-check-uma-vez.md)). ADR-0042, FLEXT ADR-038: fora do CI
   ele primeiro converge gen → fix → fmt até um ponto fixo (no máximo cinco passadas),
   depois roda os gates somente-leitura; no CI (`GITHUB_ACTIONS`) ele não converge nada e falha em
   qualquer byte que mudaria. `gen`, `fix`, `fmt`, `lock` e `ci` não são verbos públicos.
   As linhas de hook e CI são as declaradas pelo contrato de gates do repositório
   ([comandos canônicos](canonical-commands.md)). `check-full` roda só por ordem do
   operador; nenhuma forma full roda em PR ou CI. FLEXT: `make check` converge
   localmente, `make lints` é o verbo rápido entre edições, `make tests-full` é a limpeza
   e baseline fria do Testmon da qual `make tests` seleciona incrementalmente. Repos
   próprios não-FLEXT: `make check`, `make lint` e `make test`. Forks mantêm os gates do
   upstream.
4. **Valide o runtime.** Quando a fatia entrega runtime ou artefatos, `make build` e prove
   o comportamento no seu ponto de entrada real, também pelos logs de outras sessões. Um teste
   lento ou de integração vermelho numa lane é esperado onde a lane difere da ponta de
   integração; o CI o deseleciona — nunca enfraqueça o teste ou o lock para ficar verde.
5. **Gate à mão** segue [make-check-uma-vez](make-check-uma-vez.md).
6. **Commit, push, PR, merge.** Commite quando os testes estreitos da mudança e a prova
   de runtime estão verdes; o hook de commit fecha o ciclo. Commite com paths explícitos
   de um arquivo de mensagem, faça push, abra um PR no head exato, passe o CI de integração
   exigido, mescle na branch de integração. Uma nova mudança reabre o ciclo em
   `make setup`.
7. **Deploy por último**, do release publicado da revisão integrada, e prove o
   comportamento de novo no seu ponto de entrada real.
8. **Done** segue a [lei 10](../law.md): a funcionalidade acordada mesclada na ponta de
   integração, CI verde e provada em runtime; docs e ADRs atualizados e a Bead fechada com
   a evidência. DONE é obrigatório e nada desculpa parar antes: um bloqueio é removido na
   sua causa raiz (fix-forward dentro da regra 4), nunca motivo para permanecer em
   andamento; só o que apenas o operador pode conceder pausa o turno.

**Saturação do host é defeito do agente**: código ineficiente ou validação além do que a
mudança toca. **A fila do gate.** Um verbo que se admite no gate do host espera na sua
fila FIFO e a sessão espera com ele; burlar, furar, cancelar ou ampliar é proibido. Carga
do host segura só as formas full (`check-full`, `tests-full`, `mod-full`), que são
diagnóstico e nunca gate de PR ou CI; todo outro verbo roda em qualquer carga, e a
ausência deles nunca bloqueia CI.
