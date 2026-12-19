---
name: skill-creator
description: "Cria e mantém skills canônicas com frontmatter, evals e orçamentos. USE FOR: criar, editar ou iterar uma skill, ou empacotá-la em ZIP quando solicitado. DO NOT USE FOR: código comum sem autoria de skill."
license: Apache-2.0
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0038","detect:opt-in:skill-creator","effective:2026-09-07","extends:skill-governance","route:agent","subject:agents","usage:on-demand"]'
---

Componha com $skill-governance. O pai define o contrato do catálogo, a hierarquia,
as avaliações e a entrega; esta skill acrescenta o procedimento de autoria.

# [S0144] Criar e manter skills

Produza uma skill reutilizável a partir de tarefas concretas. Para uma skill existente,
retome a etapa que precisa mudar e preserve suas capacidades.

## Proveniência

- Origem: <https://github.com/ComposioHQ/awesome-claude-skills> (`skill-creator`)
- Commit: `92568c1edaff1bde5371154f036d959346c145a8`
- Licença: Apache-2.0

## Procedimento

1. Entenda os casos de uso. Reúna exemplos do operador ou confirme exemplos propostos.
   Pule esta etapa apenas quando os padrões de uso já estiverem claros.
2. Planeje recursos reutilizáveis. Escolha scripts para operações determinísticas,
   referências para consulta e assets para os artefatos produzidos. Leia os
   [exemplos de descoberta e autoria](references/authoring-examples.md) quando precisar
   formular perguntas ou comparar esses recursos.
3. Inicialize apenas uma skill nova com [init_skill.py](scripts/init_skill.py).
   Leia [inicialização e empacotamento](references/scripts-and-packaging.md) para
   argumentos, arquivos gerados e personalização. Em uma skill existente, preserve
   seu diretório e siga para a edição.
4. Edite primeiro os recursos necessários. Complete as instruções em forma
   imperativa ou infinitiva. Explique propósito, condições de uso e procedimento;
   ligue diretamente cada recurso. Ajuste exemplos e remova apenas os placeholders
   gerados que não serão utilizados.
5. Execute [quick_validate.py](scripts/quick_validate.py) no diretório editado. Um
   rascunho não comprova a skill. Confira na revisão se a prosa da descrição está em
   português, inclusive após `Use when`. A checagem sintática aceita esse marcador e
   não determina o idioma. Recuse prosa inteira em inglês. Aplique $skill-governance
   e os gates do projeto.
   Quando houver pedido de ZIP, use [package_skill.py](scripts/package_skill.py), que
   valida antes de exportar. Corrija a causa de qualquer recusa antes de repetir.
6. Meça antes de aceitar pela comparação cega de $skill-governance. A `description` é o
   gatilho: diga quando usar e quando não, em termos do pedido do operador.
7. Compare antes e depois em tarefas reais. Entregue a um revisor independente o pedido
   e os dados de entrada, sem revelar a resposta esperada. Confira o resultado e os
   efeitos observados nas três situações do catálogo. Corrija as dificuldades
   encontradas e revalide o que mudou. Consulte os
   [exemplos de autoria](references/authoring-examples.md).

## Organização do contexto

Mantenha capacidade e descoberta nos metadados; fluxo e seleção de recursos no corpo;
detalhes, schemas e exemplos nas referências. Cada informação tem um único dono.
Leia [desenho do bundle](references/bundle-design.md) para anatomia, exemplos de
scripts/referências/assets e os três níveis de carregamento. Para referências maiores
que 10 mil palavras, inclua no corpo os padrões de busca necessários.

## Uso dos scripts

Neste repositório, `make setup` provisiona o ambiente Python do catálogo. Execute os
scripts no ambiente selecionado pelo projeto e mantenha a mesma revisão da distribuição
quando consumir seus validadores. O ZIP é uma exportação opcional; a entrega canônica
permanece com o dono definido pelo pai.
