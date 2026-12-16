# Referência de Presets de Estilo

Estilos visuais curados para `frontend-slides`.

Use este arquivo para:

- a base CSS obrigatória de ajuste ao viewport
- seleção de preset e mapeamento de clima
- pegadinhas de CSS e regras de validação

Só formas abstratas; evite ilustrações, a menos que o usuário peça.

## O Ajuste ao Viewport Não É Negociável

Cada slide deve caber inteiramente em um viewport.

### Regra de Ouro

```text
Cada slide = exatamente uma altura de viewport.
Conteúdo demais = divida em mais slides.
Nunca faça rolagem dentro de um slide.
```

### Limites de Densidade

| Tipo de Slide     | Conteúdo Máximo                            |
| ----------------- | ------------------------------------------ |
| Slide de título   | 1 heading + 1 subtítulo + tagline opcional |
| Slide de conteúdo | 1 heading + 4-6 bullets ou 2 parágrafos    |
| Grade de recursos | no máximo 6 cards                          |
| Slide de código   | no máximo 8-10 linhas                      |
| Slide de citação  | 1 citação + atribuição                     |
| Slide de imagem   | 1 imagem, idealmente com menos de 60vh     |

## CSS Base Obrigatório

Use as regras canônicas de ajuste ao viewport em [CSS base](BASE_CSS.md).

## Checklist de Viewport

- todo `.slide` tem `height: 100vh`, `height: 100dvh` e `overflow: hidden`
- toda tipografia usa `clamp()`
- todo espaçamento usa `clamp()` ou unidades de viewport
- imagens têm restrições de `max-height`
- grades se adaptam com `auto-fit` + `minmax()`
- existem breakpoints de altura reduzida em `700px`, `600px` e `500px`
- se algo parecer apertado, divida o slide

## Mapeamento de Clima para Preset

| Clima                     | Bons Presets                                       |
| ------------------------- | -------------------------------------------------- |
| Impressionado / Confiante | Bold Signal, Electric Studio, Dark Botanical       |
| Empolgado / Energizado    | Creative Voltage, Neon Cyber, Split Pastel         |
| Calmo / Focado            | Notebook Tabs, Paper & Ink, Swiss Modern           |
| Inspirado / Comovido      | Dark Botanical, Vintage Editorial, Pastel Geometry |

## Catálogo de Presets

### 1. Bold Signal

- Clima: confiante, de alto impacto, pronto para keynote
- Ideal para: pitch decks, lançamentos, declarações
- Fontes: Archivo Black + Space Grotesk
- Paleta: base carvão, card focal laranja quente, texto branco nítido
- Assinatura: números de seção superdimensionados, card de alto contraste sobre campo
  escuro

### 2. Electric Studio

- Clima: limpo, ousado, com acabamento de agência
- Ideal para: apresentações a clientes, revisões estratégicas
- Fontes: apenas Manrope
- Paleta: preto, branco, acento cobalto saturado
- Assinatura: divisão em dois painéis e alinhamento editorial preciso

### 3. Creative Voltage

- Clima: energético, retrô-moderno, confiança lúdica
- Ideal para: estúdios criativos, trabalho de marca, narrativa de produto
- Fontes: Syne + Space Mono
- Paleta: azul elétrico, amarelo neon, azul-marinho profundo
- Assinatura: texturas de meio-tom, badges, contraste marcante

### 4. Dark Botanical

- Clima: elegante, premium, atmosférico
- Ideal para: marcas de luxo, narrativas ponderadas, decks de produto premium
- Fontes: Cormorant + IBM Plex Sans
- Paleta: quase-preto, marfim quente, blush, dourado, terracota
- Assinatura: círculos abstratos desfocados, filetes finos, movimento contido

### 5. Notebook Tabs

- Clima: editorial, organizado, tátil
- Ideal para: relatórios, revisões, narrativa estruturada
- Fontes: Bodoni Moda + DM Sans
- Paleta: papel creme sobre carvão com abas pastel
- Assinatura: folha de papel, abas laterais coloridas, detalhes de fichário

### 6. Pastel Geometry

- Clima: acessível, moderno, amigável
- Ideal para: visões gerais de produto, onboarding, decks de marca mais leves
- Fontes: apenas Plus Jakarta Sans
- Paleta: campo azul-claro, card creme, acentos rosa-menta-lavanda suaves
- Assinatura: pílulas verticais, cards arredondados, sombras suaves

### 7. Split Pastel

- Clima: lúdico, moderno, criativo
- Ideal para: intros de agência, workshops, portfólios
- Fontes: apenas Outfit
- Paleta: divisão pêssego + lavanda com badges menta
- Assinatura: fundo dividido, tags arredondadas, sobreposições de grade leves

### 8. Vintage Editorial

- Clima: espirituoso, movido por personalidade, inspirado em revista
- Ideal para: marcas pessoais, palestras com opinião, narrativa
- Fontes: Fraunces + Work Sans
- Paleta: creme, carvão, acentos quentes empoeirados
- Assinatura: acentos geométricos, destaques com borda, manchetes serifadas marcantes

### 9. Neon Cyber

- Clima: futurista, tecnológico, cinético
- Ideal para: IA, infra, ferramentas de dev, palestras sobre o futuro de X
- Fontes: Clash Display + Satoshi
- Paleta: azul-marinho meia-noite, ciano, magenta
- Assinatura: brilho, partículas, grades, energia de radar de dados

### 10. Terminal Green

- Clima: voltado a desenvolvedor, hacker-limpo
- Ideal para: APIs, ferramentas de CLI, demos de engenharia
- Fontes: apenas JetBrains Mono
- Paleta: GitHub dark + verde de terminal
- Assinatura: linhas de varredura, enquadramento de linha de comando, ritmo monoespaçado
  preciso

### 11. Swiss Modern

- Clima: minimalista, preciso, orientado a dados
- Ideal para: corporativo, estratégia de produto, analítica
- Fontes: Archivo + Nunito
- Paleta: branco, preto, vermelho-sinal
- Assinatura: grades visíveis, assimetria, disciplina geométrica

### 12. Paper & Ink

- Clima: literário, ponderado, conduzido por história
- Ideal para: ensaios, narrativas de keynote, decks de manifesto
- Fontes: Cormorant Garamond + Source Serif 4
- Paleta: creme quente, carvão, acento carmesim
- Assinatura: pull quotes, capitulares, filetes elegantes

## Prompts de Seleção Direta

Se o usuário já sabe o estilo que quer, deixe-o escolher diretamente pelos nomes de
preset acima em vez de forçar a geração de previews.

## Mapeamento de Sensação de Animação

| Sensação                    | Direção de Movimento                                          |
| --------------------------- | ------------------------------------------------------------- |
| Dramático / Cinematográfico | fades lentos, parallax, entradas em escala (scale-in) grandes |
| Tecnológico / Futurista     | brilho, partículas, movimento de grade, texto embaralhado     |
| Lúdico / Amigável           | easing elástico, formas arredondadas, movimento flutuante     |
| Profissional / Corporativo  | transições sutis de 200-300ms, slides limpos                  |
| Calmo / Minimalista         | movimento muito contido, espaço em branco em primeiro lugar   |
| Editorial / Revista         | hierarquia forte, alternância escalonada de texto e imagem    |

## Pegadinha de CSS: Negação de Funções

Nunca escreva isto:

```css
right: -clamp(28px, 3.5vw, 44px);
margin-left: -min(10vw, 100px);
```

Os navegadores ignoram isso silenciosamente.

Sempre escreva isto em vez disso:

```css
right: calc(-1 * clamp(28px, 3.5vw, 44px));
margin-left: calc(-1 * min(10vw, 100px));
```

## Tamanhos de Validação

Teste no mínimo:

- Desktop: `1920x1080`, `1440x900`, `1280x720`
- Tablet: `1024x768`, `768x1024`
- Mobile: `375x667`, `414x896`
- Celular na horizontal: `667x375`, `896x414`

## Antipadrões

Não use:

- templates de startup roxo sobre branco
- Inter / Roboto / Arial como voz visual, a menos que o usuário queira explicitamente
  neutralidade utilitária
- paredes de bullets, tipografia minúscula ou blocos de código que exigem rolagem
- ilustrações decorativas quando geometria abstrata faria o trabalho melhor
