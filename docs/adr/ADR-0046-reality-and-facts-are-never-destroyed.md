# ADR-0046 — Realidade e fatos nunca são destruídos; registros são unidos sem duplicar

<!-- TOC START -->

- [Contexto](#contexto)
- [Decisão](#decisao)
- [Consequências](#consequencias)

<!-- TOC END -->

**Status:** Accepted, 2026-12-15. **Escopo:** todo dado reconciliável entre duas ou mais
fontes (planilhas de controle, Nibo, extratos, Jira, beads, docs). Vale para agentes e
para código. **Beads:** `ag-usdv`; reconciliação COSM206 em `cosmos-2qhef(.1-.4)`.

## Contexto

Em 15/12/2026 o operador foi consultado sobre dois impasses reais de conciliação:

1. Uma baixa de recebimento sem referência única (mesma cliente, mesmo valor, sem
   número de NF): a regra estrita atual recusa; desempatar por data ou stakeholder
   seria regra nova, e a suíte proíbe inventá-la.
2. Trinta divergências de valor líquido entre a planilha de controle do operador e o
   Nibo (ex.: FRIBON controle 175086 × baixa 185763 repetida; Facesp 184403 ×
   192525 até outubro).

O operador respondeu com a regra suprema (verbatim):

> NAO ACEITO DE FORMA ALGUMA QQ TENTATIVA DE DESTRUIR A REALIDADE E FATOS, ISSO
> TEM QUE SER TOTALMENTE, COMPLETAMENTE IMPEDIDO DE ACONTECER NO FUTURO
>
> O QUE E REALIDADE, O QUE E FATO, E UMA QUESTAO DE RESOLUCAO DA QUESTAO, SEM
> FORCAR E SEM DESCARTAR

## Decisão

1. Registros são **unidos sem duplicar**: um fato tem um dono; observação
   duplicada é consolidada com sua proveniência, nunca descartada.
2. Divergência entre fontes é **evidência a investigar**: nem forçar concordância
   nem descartar. A resolução nomeia a fonte canônica **por campo**, com a
   evidência que decidiu.
3. Ambiguidade **nunca** se resolve descartando dado: a recusa estrita permanece
   até uma regra autorizada resolvê-la.
4. Nenhuma operação destrói um fato observado: sem deleção, sobrescrita ou
   normalização apenas para os registros concordarem.

## Consequências

- A baixa ambígua continua recusada (comportamento correto); as duas observações
  ficam registradas até o documento discriminante (extrato/NF).
- As divergências controle × Nibo são resolvidas campo a campo: valor recebido
  pertence à baixa/extrato; valor esperado pertence ao controle; cada diferença é
  explicada pela composição da baixa, preservando os dois números.
- Qualquer tentativa futura de "limpar" registros para bater totais é violação
  desta ADR e deve ser bloqueada em revisão e em teste.
