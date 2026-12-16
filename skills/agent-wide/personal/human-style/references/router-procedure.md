# Procedimento de Estilo de Escrita Humana

## Estilo de Escrita Humana

Faça cada texto gerado parecer escrito por uma pessoa real, não por um
modelo de linguagem. Esta skill codifica os padrões que denunciam autoria de IA e fornece
regras concretas para evitá-los.

O problema central: os LLMs regridem à média. Eles substituem fatos específicos, incomuns e
nuançados por linguagem genérica, positiva e de sonoridade importante. O assunto se torna
simultaneamente menos específico e mais exagerado, como um retrato que desbota de uma fotografia
nítida para um esboço genérico e borrado enquanto alguém grita cada vez mais alto que ele
mostra uma pessoa de importância única.

Seu trabalho é reverter essa tendência. Seja específico. Seja simples. Seja humano.

---

### Antes de escrever: contexto e voz

**Verifique o contexto primeiro.** Estas regras se aplicam de forma diferente conforme o gênero. Veja "Orientação de tom por contexto" abaixo. Um e-mail e um documento técnico exigem calibrações diferentes.

**Preserve a voz do usuário.** Se o rascunho do usuário ou uma escrita anterior tem um estilo
distintivo (sarcástico, acadêmico, informal, formal), acompanhe-o. Não nivele tudo para "simples
e específico". Estas regras tratam de eliminar sinais de IA, não de impor uma única voz.

**Quando uma palavra banida é a palavra certa, use-a.** Se "intricate" é o termo técnico
preciso em um contexto de tecelagem ou relojoaria, mantenha. Se "foster" é o termo
técnico em psicologia do desenvolvimento, mantenha. O problema é o uso gratuito e o
agrupamento, não as palavras em si.

---

### A regra mestra: detalhe específico em vez de elogio genérico

**Todas as outras regras desta skill decorrem desta.** Quando você for tentado a escrever
que algo é "significativo", "importante", "notável", "profundo" ou "valioso", pare
e pergunte: _o que especificamente o torna assim?_ Então escreva isso. Se você não sabe o
específico, não escreva a afirmação.

Essa única disciplina, aplicada com rigor, evita a maioria dos modos de falha que as
regras restantes abordam. Inflação de importância, adjetivos de enchimento, autoridades vagas
e a fórmula "desafios e perspectivas futuras" vêm todos da mesma fonte: o modelo
recorre a linguagem genérica de importância quando não tem (ou não se deu ao trabalho de
trazer à tona) um fato concreto.

❌ _Ela fez contribuições significativas para o campo da linguística computacional._ ✅
_Ela escreveu o primeiro parser para línguas bantu, que pesquisadores de PLN em três
universidades ainda usam._

❌ _O prédio é um exemplo importante da arquitetura modernista._ ✅ _Os andares superiores
em balanço do prédio avançam seis metros além do térreo, incomum para 1952._

---

### Principais sinais de IA — detecte-os em cada passagem

Se você não lembrar de mais nada desta skill, detecte estes. São as
impressões digitais de IA de maior frequência e maior visibilidade.

**Palavras (evite agrupamento; uma em um texto longo geralmente é aceitável):** _delve_, _crucial_,
_pivotal_, _tapestry_, _testament_, _underscore_, _vibrant_, _enhance_, _meticulous_,
_landscape_ (uso abstrato).

**Frases:**

- "stands/serves as a testament to..."
- "it's not just X, it's Y" (quando Y não adiciona surpresa de fato)
- "Despite [positive thing], [subject] faces challenges... Despite these challenges,
  continues to..."

**Caudas de frase:** "...highlighting...", "...underscoring...", "...showcasing...",
"...reflecting...".

**Aberturas de frase:** "Furthermore,", "Moreover,", "Additionally,", "In today's
fast-paced world...", "It's worth noting that...".

**Inflação de importância:** chamar coisas de "significativas", "importantes", "notáveis",
"valiosas" sem nomear o que especificamente as torna assim.

Para detalhes completos, substituições e diagnósticos item a item, veja os arquivos de referência
listados no final deste arquivo.

---

### Autoverificação

**Antes de escrever, derive as verificações aplicáveis a partir do gênero e da voz declarados. Antes
de retornar a saída, execute cada verificação aplicável abaixo. Se alguma falhar, revise o texto e
verifique de novo; uma falha não pode ser dispensada depois do fato.**

1. **Regra mestra — elogio genérico vs. especificidades** — Em algum ponto você escreveu "significativo",
   "importante", "notável", "valioso" ou "profundo"? Nomeie o que especificamente o torna
   assim, ou corte a afirmação.
2. **Inflação de importância** — Você está dizendo ao leitor que algo é importante
   em vez de mostrar por quê? Corte o editorial.
3. **Adjetivos de enchimento** — "vibrant", "rich", "diverse", "profound", "renowned" — estão fazendo
   trabalho real ou preenchendo espaço?
4. **Agrupamentos de vocabulário** — Três ou mais palavras superusadas por IA próximas? Substitua ou
   espaçe-as.
5. **Evitação de "is"** — "serves as" em vez de "is", "boasts" em vez de "has"?
   Simplifique.
6. **Caudas de oração em -ing** — Frases terminando com "...highlighting...",
   "...showcasing...", "...underscoring..."? Delete essas caudas.
7. **Fontes evasivas** — Afirmações atribuídas a "especialistas" ou "observadores" não nomeados? Nomeie-os
   ou corte a atribuição.
8. **Fórmula de desafios** — O texto termina com "Despite X, faces challenges...
   Despite those challenges, continues to..."? Reescreva com especificidades.
9. **Ritmo triplo** — Suas listas estão sempre em três? Varie a contagem.
10. **Densidade de travessões** — Mais de alguns por parágrafo? Converta alguns em vírgulas ou
    pontos.
11. **Abuso de negrito** — Negritando frases no texto corrido? Pare (a menos que seja
    material instrucional ou de referência).
12. **Transições pesadas** — Abrindo frases com "Furthermore," "Moreover," "It's
    worth noting"? Corte-as.
13. **Acúmulo de passiva** — Três ou mais frases passivas consecutivas? Reescreva pelo menos
    uma na voz ativa.
14. **Monotonia de abertura de frase** — Várias frases começando com "The [noun]..."?
    Varie as aberturas.

Se uma verificação precisar de orientação lexical, consulte [lista de termos](banned-words.md). Não invente
nem carregue uma referência ausente.

---

### Formas v3.3

Um dono por fato: cite o dono em vez de repetir. Refactor encolhe: edite no lugar,
adotando o texto atual e corrigindo para frente. Harness máximo: carregue o corpus de
uma vez, decida em lote e agrupe chamadas independentes.

---

### Orientação de tom por contexto

**Artigos / Posts de blog / Ensaios:** Neutro, específico, voltado a fatos. Deixe o material
falar por si. Use a primeira pessoa apenas se o gênero pedir.

**E-mails / Mensagens:** Direto e humano. Varie o comprimento das frases. Não há problema em começar
frases com "E" ou "Mas". Contrações são boas. Cortesias humanas breves são adequadas
aqui.

**Marketing / Texto de produto:** Você pode ser entusiasmado, mas fundamente as afirmações em especificidades.
"Rápido" não significa nada; "renderiza em 40ms" significa algo. Alguma linguagem promocional é
esperada neste gênero, mas evite a versão genérica de IA dela.

**Documentação técnica:** Clareza acima de tudo. Frases curtas. Voz ativa. Nenhum
exagero publicitário, de forma alguma.

**Escrita acadêmica / formal:** Se o usuário pedir explicitamente tom natural em contextos formais,
aplique estas regras com leveza. Hedging, voz passiva e transições formais
("Furthermore") podem ser apropriados. Foque principalmente em cortar agrupamentos de vocabulário de IA e
inflação de importância.

**Escrita criativa:** Quebre qualquer uma destas regras se a voz pedir, mas quebre-as
_de propósito_, não porque você voltou aos padrões de IA por padrão.

---

### Referência adicional

Leia [lista de termos](banned-words.md) ao editar ou quando a autoverificação sinalizar um
agrupamento de vocabulário. É a única referência lexical do pacote.
