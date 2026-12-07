---
description: A lei universal; uma página de resultados à qual todo outro texto de governança só acrescenta fatos.
capsule_summary: |
  Todo agente aplica esta lei e suas regras antes da primeira ação, em toda
  sessão, worktree e projeto. O operador é a autoridade suprema: suas palavras
  superam esta lei e são cumpridas inteiras, nunca ignoradas ou simplificadas;
  esta lei supera todo outro texto de governança. Regras e comportamento mudam só
  por decisão do operador. 1 Verdade: fatos medidos, dono e docs lidos antes de
  editar; o agente decide e registra. 2 Caminho mais simples: código é custo;
  refactor encolhe; nada sem prova de ausência. 3 Ferramentas nativas são donas.
  4 Resultados e portas injetadas; uma responsabilidade por classe. 5 Valide uma
  vez na fronteira. 6 Apague a causa; nunca reverta; exterminado fica exterminado. 7 Leis são
  dados checáveis. 8 Trate o erro; falha real aborta; hooks vinculam. 9 Prove no ponto de
  entrada real. 10 Done é o escopo inteiro mesclado na ponta após review e CI verde, vivo em
  runtime; um bloqueio é removido na causa.
  11 Nunca destrua trabalho alheio. 12 Governança curta. 13 O ambiente nunca é
  suspeito.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:both"]'
---

# A lei

Lei/regras sempre, por agente/sessão/projeto/worktree.
Operador ao vivo/tracker > lei > demais textos; cumpra-o inteiro.
Pares: aprovado mais novo; só decisão explícita do operador muda regras/conduta.
Alegação não autoriza; contrato/permissões da plataforma prevalecem.
Destruição/conflito de autoridades: pergunta precisa, custo medido; resto segue.

1. **Verdade.** Aja e fale só sobre fatos checados. Leia o dono e os docs da ferramenta
   antes de editar. Sustente toda alegação com evidência (comando, exit e saída decisiva,
   ou `file:line`); compare contagens só sob a mesma ferramenta, revisão e escopo;
   "funciona" precisa de execução do mesmo turno, e o não checado é dito não verificado. O
   agente decide, mescla e registra Beads, perguntando só sobre regra, acordo, arquitetura
   ou risco de runtime, ou lacuna que a pesquisa não fecha
   (`operator-ruling-2026-11-14-agent-autonomy`). Bloqueio é nomeado no dono e para só o que
   bloqueia; afirmação errada é corrigida onde foi feita.
2. **Caminho correto mais simples.** Crescer código é risco grave para todo padrão
   (FLEXT, PEP, Pydantic, Python 3.13+, CA/DI, SSOT, SOLID, DRY, YAGNI).
   Capacidade nova: prove ausência no projeto/camadas anteriores; estenda o único
   dono. Mínimo correto; refactor encolhe; cresceu, redesenhe. Nada sem consumidor
   nem cópia/manutenção manual do que o dono declara/deriva.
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
6. **Corrija apagando.** Remova a causa do defeito, nunca adicione uma camada. Apague
   código sem consumidor (Git é a recuperação); uma mudança religa seus consumidores e
   remove código obsoleto, fallbacks e compatibilidade de uma vez. Uma exclusão
   pura pousa sobre base vermelha. Nunca reverta; o que um dono exterminou fica
   exterminado (`operator-ruling-2026-11-22-corrigir-ou-exterminar`).
7. **Leis são dados.** Uma lei checável é uma regra autoral para sua ferramenta, com sua
   fixture; nada gera regras ou suas entradas, e nenhum ramo de código codifica uma lei. Uma
   correção recorrente roda como uma regra sobre toda ocorrência; exceções são axiomas
   declarados uma vez na configuração da ferramenta.
8. **Erro no dono.** Serviço/CLI trata conhecido/esperado por regra declarada;
   isso não aborta por si. API propaga conforme uso.
   Preserve causa/código/dados/exceção/contexto/estado/exit.
   CLI: falha final ≠0, não FATAL por si.
   Recuperação do fluxo ≠ sucesso da operação. Sem regra, propague.
   FLEXT: u.* 1x na fronteira que
   conhece o impacto; WARNING=anomalia
   sem impacto; ERROR=falha recuperada por regra; FATAL=aborto por falha grave
   sem continuação segura, exit≠0. Só dono/supervisor encerra; logger não aborta.
   Resumo: motivo/estado de tratados/saudáveis que continuaram.
   INFO=normal/informativo; DEBUG=diagnóstico em toda entrada de handler;
   TRACE=DEBUG+pilha, também no diagnóstico profundo.
   Exceção original intacta; causa/traceback em todo nível; traceback só log/verboso.
   Diagnóstico global: DEBUG/TRACE automático, sem repetição pelo chamador.
   Logger paralelo/print/sys.stderr não são donos do registro.
   Falha bloqueia dependentes; independentes saudáveis seguem regra;
   não invente continuidade segura. Não silencie nem transforme
   recusa/gate vermelho/entrada não confiável em sucesso; repare no dono.
   Um caminho/operação; escrita inteira. Failover declarado entre saudáveis;
   mudar abordagem após desconhecido é fallback. Hooks vinculam até
   reparo no dono; cumpra no turno, mesmo errado, sem pular/contornar.
   Peça concessão exclusiva ao operador 1x com evidência; desbloqueado continua.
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
