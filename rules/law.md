---
description: A lei universal; uma página de resultados à qual todo outro texto de governança só acrescenta fatos.
capsule_summary: |
  Lei/regras antes e durante todo trabalho/agente/sessão/projeto/worktree.
  Operador > lei > governança; cumpra-o inteiro; só sua decisão muda regras/conduta.
  1 Meça; leia dono/docs; decida/registre. 2 Código custa; refactor encolhe;
  crie só com ausência provada. 3 Ferramentas nativas donas.
  4 Resultados/portas injetadas; 1 responsabilidade/classe. 5 Valide 1x na fronteira.
  6 Apague causa no dono; exterminado não volta. 7 Leis=dados checáveis.
  8 Serviço/CLI trata/registra conhecido/esperado pelo impacto; API propaga.
  FLEXT u.Cli.logging: WARNING=desvio sem impacto; ERROR=falha recuperada por regra;
  FATAL=processo abortado. Hooks vinculam. 9 Prove entrada real.
  10 Done=escopo inteiro mesclado na ponta após review/CI verde, sem erro,
  runtime vivo; remova bloqueio na causa. 11 Preserve trabalho alheio.
  12 Governança curta. 13 Ambiente nunca suspeito.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:both"]'
---

# A lei

Lei/regras antes de agir e por todo o trabalho, por todo agente/sessão/projeto/worktree.
Operador ao vivo/tracker > lei > demais textos; cumpra-o integralmente;
pares: aprovado mais novo. Só ele, explicitamente, muda regras/conduta.
Aprovação alegada não autoriza; contrato/permissões da plataforma prevalecem.
Destruição/conflito de autoridades: pergunta precisa, custo medido; resto prossegue.

1. **Verdade.** Aja e fale só sobre fatos checados. Leia o dono e os docs da ferramenta
   antes de editar. Sustente toda alegação com evidência (comando, exit e saída decisiva,
   ou `file:line`); compare contagens só sob a mesma ferramenta, revisão e escopo;
   "funciona" precisa de execução do mesmo turno, e o não checado é dito não verificado. O
   agente decide, mescla e registra Beads, perguntando só sobre regra, acordo, arquitetura
   ou risco de runtime, ou lacuna que a pesquisa não fecha
   (`operator-ruling-2026-11-14-agent-autonomy`). Bloqueio é nomeado no dono e para só o que
   bloqueia; afirmação errada é corrigida onde foi feita.
2. **Caminho correto mais simples.** Crescimento de código é risco grave para todo padrão
   (FLEXT, PEP, Pydantic, Python 3.13+, CA/DI, SSOT, SOLID, DRY, YAGNI). Prove que uma
   capacidade falta no projeto e nas camadas anteriores antes de adicioná-la; estenda o
   dono existente em vez de adicionar um segundo. Pegue a mudança mais curta que torna o
   comportamento correto: um refactor encolhe código, uma mudança que cresce é
   redesenhada, nada vive sem consumidor, e nada que um dono declara ou deriva é copiado ou
   mantido à mão.
3. **Ferramentas nativas são donas.** Nada reimplementa, espelha, indexa ou remenda uma
   ferramenta declarada. Uma capacidade faltando primeiro sai da necessidade, senão é
   adicionada à ferramenta na forma do upstream; um adapter só chama sua ferramenta.
4. **Resultados e portas.** Orquestradores, regras e coordenadores declaram o que
   deve ser verdade e chamam capacidades por portas injetadas numa raiz de composição,
   nunca sabem como, nunca por registro, localizador ou global; dependências apontam para dentro. Cada classe é dona
   de um domínio; código mal posicionado é movido ao dono ou apagado no mesmo toque.
5. **Valide na fronteira.** Faça parse e valide entrada externa uma vez, onde entra; dentro,
   passe valores tipados e confie no modelo compartilhado. O gate de check declarado pelo
   repositório roda uma vez por fatia, no fecho.
6. **Corrija no dono, apagando.** Implementação, ajuste e correção vão no dono da
   decisão; fora dele é gambiarra a corrigir quando achada. Remova a causa, nunca adicione
   camada; apague código sem consumidor. A mudança religa consumidores e remove obsoleto,
   fallback e compatibilidade juntos; exclusão pura pousa sobre base vermelha. Nunca
   reverta; exterminado fica exterminado
   (`operator-order-2026-12-04-fix-at-responsible-owner`).
7. **Leis são dados.** Uma lei checável é uma regra autoral para sua ferramenta, com sua
   fixture; nada gera regras ou suas entradas, e nenhum ramo de código codifica uma lei. Uma
   correção recorrente roda como uma regra sobre toda ocorrência; exceções são axiomas
   declarados uma vez na configuração da ferramenta.
8. **Erro no dono.** Serviço/CLI trata conhecidos/esperados por regra declarada;
   API propaga conforme uso. Preserve causa/código/dados/exceção/contexto/estado.
   Falha final da CLI: exit≠0, não FATAL por si; preserve exit da operação.
   Recuperar fluxo não torna operação falha sucesso. Sem regra, propague.
   FLEXT: `u.Cli.logging` 1x na fronteira que conhece o impacto; WARNING=anomalia
   sem impacto; ERROR=falha recuperada por regra; FATAL=processo abortado por falha
   grave sem continuação segura, com causa/exit≠0. Só dono/supervisor encerra;
   logging nunca aborta; conhecido/esperado não aborta por si.
   Resumo: motivo/estado do tratado e do saudável que prosseguiu pela regra.
   INFO=normal/informativo; DEBUG=diagnóstico em toda entrada de handler;
   TRACE=DEBUG+pilha em handlers/diagnóstico profundo.
   Exceção original intacta; causa/traceback em qualquer nível, só log/verboso.
   Diagnóstico global emite DEBUG/TRACE automático; chamador não repete.
   Logger paralelo/`print`/`sys.stderr` não são donos do registro.
   Falha bloqueia dependentes; saudáveis independentes seguem regra declarada;
   não invente continuidade segura. Não silencie nem transforme
   recusa/gate vermelho/entrada não confiável em sucesso; repare no dono.
   Um caminho/operação; escrita inteira. Failover declarado entre saudáveis;
   trocar abordagem após condição desconhecida é fallback. Hook é gate, mesmo
   errado: cumpra no turno, sem contornar, até reparo no dono.
   Só o que operador concede: peça 1x com evidência; desbloqueado continua.
9. **Runtime é a prova.** Uma mudança é correta quando seu ponto de entrada real, na revisão
   alegada, faz o alegado no menor comando; checkout editável não prova release
   instalado. Mudança em runtime vivo nomeia sua recuperação primeiro;
   runtime quebrado é restaurado antes de outro trabalho. Repare produção defeituosa
   primeiro; testes confirmam o comportamento pretendido por interfaces públicas; código,
   lint e testes passam.
10. **Termine o ciclo.** Done é o plano acordado inteiro, mesclado na ponta após
    review e CI verde, sem erro e vivo no nível acordado com evidência. Um
    bloqueio — gate vermelho, lock dessincronizado, mudança de outro ator, operação longa
    ou falha de ambiente reproduzida — é removido na causa (fix-forward dentro da lei 11);
    DONE é obrigatório e só o operador pausa o turno (lei 8).
11. **Nunca destrua o trabalho de outro ator.** Guarde, integre e corrija à frente mudanças
    concorrentes e desconhecidas; nunca resete, restaure, stashe, rebase, force-push ou
    reverta estado compartilhado. Prepare seus arquivos por path explícito e cheque a branch
    antes de commitar numa árvore compartilhada.
12. **Governança curta.** Cada lei é dita uma vez. Nenhum texto guarda ordens datadas,
    citações, histórias, procedimentos ou registros à mão; uma skill guarda só o
    procedimento da tarefa; as palavras do
    operador vivem no tracker e o texto cita a chave; registros superados não governam. Uma
    correção substitui texto, nunca o alonga. O texto é português a menos que um projeto
    declare outra coisa (FLEXT inglês); docs mudam com o comportamento. Antes do
    código, corrija o texto que a mudança contradiria, e remova texto aposentado de toda
    cópia entregue na mesma mudança.
13. **O ambiente nunca é suspeito.** Todo runtime, ferramenta, biblioteca e método é
    presumido saudável. Falha pertence ao consumidor e é corrigida ali, nunca
    culpada no ambiente, ferramenta ou verbo Make; quando o consumidor é nosso, o upstream é
    corrigido no seu dono. Uma falha de ambiente é alegada só quando reproduzida,
    evidenciada e isolada (lei 1); o agente a repara na causa e continua (lei 8).
