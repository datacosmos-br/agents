---
name: gov-automation-cycle
description:
  Orquestre uma fatia FLEXT pelas skills de gates, reescrita autorizada, runtime,
  evidência CRG e entrega.
metadata:
  aihub.tags: '["decision:ADR-0020","effective:2026-09-11","route:project"]'
---

# [C0014] Ciclo de automação FLEXT

Execute uma fatia aprovada do tracker. Resolva o projeto e a revisão consumida pelo
preflight vigente; `$flext-development` identifica a lei FLEXT correspondente.

1. Componha `$flext-gates-as-products` e `$make-check` para selecionar os verbos,
   ambiente, configuração e gates declarados pelo projeto. Esses donos controlam
   provisionamento, convergência, testes e o hook de commit.
2. Quando a fatia autorizar uma reescrita estrutural, invoque `$codemod`. O catálogo
   empacotado do motor e o overlay do projeto são suas entradas; autoria e aplicação
   seguem o procedimento da skill e o guia vigente do workspace.
3. Exercite o comportamento público pelo dono de runtime. Use os gates nativos
   selecionados no passo 1 e `$verification-loop` para registrar as provas.
4. Quando a integração CRG estiver selecionada, invoque `$crg` para evidência de
   mudanças, resíduos e impacto. A skill resolve frescor e gramática; AI Hub mantém
   a instalação e o coletor. Confirme candidatos de código morto na fonte.
5. Entregue a fatia por `rules/git/gitflow-branch-pr.md` e
   `rules/workflow/agent-delivery-doctrine.md`. Registre a revisão integrada e a
   prova de runtime exigida pelo escopo.

Retorne o dono alterado, consumidores religados, catálogo de regras utilizado,
comandos com diretório/exit/saída decisiva, evidência CRG quando aplicável e estado
da integração. A autorização da fatia determina seus efeitos.
