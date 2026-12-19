# ADR-0049 - Códigos globais dos artefatos de governança

<!-- TOC START -->

- [Contexto](#contexto)
- [Decisão](#decisao)
- [Opções consideradas](#opcoes-consideradas)
- [Consequências](#consequencias)

<!-- TOC END -->

**Status:** Accepted (operador, 2026-12-18).
**Scope:** `rules/law.md` (lei 12), `src/agents_governance/gates/codes_gate.py`
(`python -m agents_governance codes check|apply`), `docs/codes-index.md`,
`custom.mk`, `tests/test_codes_gate.py`, `skills/agent-wide/personal/agents-refactor`,
`docs/adr/README.md`, projeção `~/.agents`.

## Contexto

A ordem do operador em 2026-12-18 pede que todas as skills tenham códigos-número, que se
referenciem por eles e que o mesmo padrão valha em documentos de projeto, ADRs, memória,
Notion, Confluence e Jira. Antes, um artefato era citado pelo caminho ou pelo nome, e o
texto de uma regra era copiado em outra superfície; a cópia passava a divergir do dono.

O catálogo medido tem 37 regras, 150 skills, 24 comandos e 33 ADRs. Nenhuma identidade
numérica estável existia para regra, skill ou comando; ADRs já têm número no nome.

## Decisão

1. Todo artefato do catálogo de governança declara um código numérico único: regra
   `R####`, skill `S####`, comando `C####`, ADR `A####` (derivado de `ADR-####`).
2. `docs/codes-index.md` é a SSOT da correlação código → caminho e estado (`ativo` ou
   `aposentado`); `python -m agents_governance codes apply` a gera e `codes check` a
   valida.
3. Código é estável: nunca é reutilizado nem renumerado. Remover o artefato aposenta o
   código; renomear mantém o código e atualiza o caminho; alias histórico só muda por
   decisão do operador com mapa de migração.
4. Referência entre artefatos usa o código com a seção (ex.: `S0013 §Processo`), nunca a
   cópia do texto. Documentos de projeto, memória, Notion, Confluence e Jira usam o mesmo
   código quando a referência for permitida pela direção dos ponteiros.
5. O gate roda no pre-check: aplica localmente e verifica no CI, como as demais
   convergências. Uma cópia antiga em qualquer fonte é mudança incompleta.
6. Doc/runbook e `AGENTS.md` de projeto não recebem código próprio: referenciam os códigos
   do catálogo.

## Opções consideradas

- **Código no frontmatter:** rejeitada; os validadores de regra, comando e perfil exigem
  campos exatos e a mudança de schema não é necessária para uma identidade visível.
- **Código derivado da ordem alfabética a cada execução:** rejeitada; inserir um artefato
  renumeraria todos os seguintes, contra a estabilidade.
- **Numeração manual num documento editável:** rejeitada; a SSOT editada à mão diverge do
  catálogo e não tem verificação.

## Consequências

- Os 244 artefatos atuais declaram código; o índice é gerado e verificado.
- Um código aposentado permanece no índice e nunca é entregue a outro artefato.
- A referência fica curta e resolvível globalmente, e a duplicação de texto entre
  artefatos passa a ser detectável por revisão.
- O orçamento de cápsula e o limite de tokens por regra continuam valendo; o índice não
  entra na cápsula.
