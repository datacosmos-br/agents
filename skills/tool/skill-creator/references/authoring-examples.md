# Exemplos de descoberta e autoria

Consulte para levantar casos concretos, planejar recursos e editar instruções.

## Sumário

- [Entender os casos](#etapa-1-entender-a-skill-com-exemplos-concretos)
- [Planejar recursos](#etapa-2-planejar-o-conteúdo-reutilizável-da-skill)
- [Editar a skill](#etapa-4-editar-a-skill)
- [Iterar](#etapa-6-iterar)

### Etapa 1: Entender a skill com exemplos concretos

Pule esta etapa apenas quando os padrões de uso da skill já estiverem claros. Ela
continua útil mesmo ao trabalhar com uma skill existente.

Para criar uma skill eficaz, compreenda exemplos concretos de como ela será usada.
Essa compreensão pode vir de exemplos fornecidos pelo usuário ou de exemplos propostos
e validados com o retorno dele.

Por exemplo, ao criar uma skill image-editor, as perguntas relevantes incluem:

- "Quais funcionalidades a skill image-editor deve oferecer? Edição, rotação, algo
  mais?"
- "Pode dar alguns exemplos de como esta skill seria usada?"
- "Imagino pedidos como 'Remova os olhos vermelhos desta imagem' ou 'Gire esta imagem'.
  Há outras formas de uso que você imagina?"
- "O que o usuário diria para acionar esta skill?"

Evite sobrecarregar o usuário com muitas perguntas em uma única mensagem. Comece pelas
mais importantes e aprofunde conforme a necessidade para obter melhores resultados.

Conclua esta etapa quando estiverem claras as funcionalidades que a skill deve oferecer.

### Etapa 2: Planejar o conteúdo reutilizável da skill

Para transformar exemplos concretos em uma skill eficaz, analise cada exemplo:

1. Considere como executá-lo do zero
2. Identifique quais scripts, referências e assets ajudariam a repetir esses fluxos
   de trabalho

Exemplo: Ao criar uma skill `pdf-editor` para pedidos como "Ajude a girar este PDF",
a análise mostra:

1. Girar um PDF exige reescrever o mesmo código a cada vez
2. Seria útil incluir na skill um script `scripts/rotate_pdf.py`

Exemplo: Ao projetar uma skill `frontend-webapp-builder` para pedidos como "Crie um
aplicativo de tarefas" ou "Crie um painel para acompanhar meus passos", a análise
mostra:

1. Criar uma aplicação web frontend exige a mesma estrutura inicial HTML/React a cada
   vez
2. Seria útil incluir na skill um modelo `assets/hello-world/` com os arquivos do
   projeto inicial HTML/React

Exemplo: Ao criar uma skill `big-query` para pedidos como "Quantos usuários fizeram
login hoje?", a análise mostra:

1. Consultar o BigQuery exige redescobrir os schemas e relacionamentos das tabelas a
   cada vez
2. Seria útil incluir na skill um arquivo `references/schema.md` que documente os
   schemas das tabelas

Para definir o conteúdo da skill, analise cada exemplo concreto e liste os recursos
reutilizáveis que serão incluídos: scripts, referências e assets.

### Etapa 4: Editar a skill

Ao editar uma skill nova ou existente, considere que outra instância do agente irá
utilizá-la. Inclua informações úteis que não sejam óbvias para o agente. Identifique
quais conhecimentos procedurais, detalhes de domínio ou assets reutilizáveis ajudariam
essa outra instância a executar as tarefas com mais eficácia.

#### Comece pelos recursos reutilizáveis

Comece a implementação pelos recursos identificados acima: arquivos em `scripts/`,
`references/` e `assets/`. Esta etapa pode exigir informações do usuário. Por
exemplo, ao implementar uma skill `brand-guidelines`, o usuário pode precisar fornecer
recursos da marca ou modelos para `assets/`, ou documentação para `references/`.

Exclua também os arquivos e diretórios de exemplo que não serão necessários. O script
de inicialização cria exemplos em `scripts/`, `references/` e `assets/` para
demonstrar a estrutura, mas a maioria das skills não precisa de todos eles.

#### Atualize o SKILL.md

**Estilo de escrita:** Escreva toda a skill na **forma imperativa ou infinitiva**, com o
verbo no início da instrução, sem usar a segunda pessoa. Use linguagem objetiva e
instrucional, como "Para realizar X, faça Y", em vez de "Você deve fazer X" ou "Se você
precisar fazer X". Isso mantém consistência e clareza para o consumo por IA.

Para completar o SKILL.md, responda:

1. Qual é o propósito da skill, em poucas frases?
2. Quando a skill deve ser usada?
3. Na prática, como o agente deve usar a skill? Referencie todos os recursos
   reutilizáveis desenvolvidos acima para que o agente saiba utilizá-los.

### Etapa 6: Iterar

Após testar a skill, o usuário pode pedir melhorias. Isso costuma acontecer logo
depois do uso, quando o contexto de seu desempenho ainda está recente.

**Fluxo de iteração:**

1. Use a skill em tarefas reais
2. Observe dificuldades ou ineficiências
3. Identifique como atualizar o SKILL.md ou os recursos incluídos
4. Implemente as mudanças e teste novamente
