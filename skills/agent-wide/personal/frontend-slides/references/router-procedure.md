# Procedimento do Frontend Slides

## Frontend Slides

Crie apresentações HTML sem dependências e ricas em animação que rodam inteiramente no
navegador.

Inspirado pela abordagem de exploração visual apresentada no trabalho de
[zarazhangrui](https://github.com/zarazhangrui).

### Quando Ativar

- Criar um deck de palestra, pitch deck, deck de workshop ou apresentação interna
- Converter slides `.ppt` ou `.pptx` em uma apresentação HTML
- Melhorar o layout, o movimento ou a tipografia de uma apresentação HTML existente
- Explorar estilos de apresentação com um usuário que ainda não sabe sua preferência de
  design

### Inegociáveis

1. **Zero dependências**: produza um único arquivo HTML autocontido com CSS e JS inline,
   a menos que o usuário contrate explicitamente um artefato completo de múltiplos
arquivos.
2. **O ajuste ao viewport é obrigatório**: cada slide deve caber dentro de um viewport
   sem
   rolagem interna.
3. **Mostre, não conte**: use previews visuais em vez de questionários abstratos de
   estilo.
4. **Design distintivo**: evite decks genéricos com gradiente roxo, Inter sobre branco e
   aparência de template.
5. **Qualidade de produção**: mantenha o código comentado, acessível, responsivo e
   performático.

Antes de gerar qualquer arquivo, valide o conteúdo, o destino de saída, o modo do
artefato, os assets,
a seleção de estilo, a matriz de viewport e as ferramentas de validação necessárias. Em
seguida, leia
[predefinições de estilo](STYLE_PRESETS.md) para o contrato canônico de apresentação.

### Workflow

#### 1. Detectar o Modo

Escolha um caminho:

- **Nova apresentação**: o usuário tem um tópico, notas ou um rascunho completo
- **Conversão de PPT**: o usuário tem `.ppt` ou `.pptx`
- **Aprimoramento**: o usuário já tem slides HTML e quer melhorias

#### 2. Descobrir o Conteúdo

Pergunte apenas o mínimo necessário:

- propósito: pitch, ensino, palestra em conferência, atualização interna
- duração: curta (5-10), média (10-20), longa (20+)
- estado do conteúdo: texto final, notas rascunhadas, apenas o tópico

Se o usuário tiver conteúdo, peça que ele cole antes da estilização.

#### 3. Descobrir o Estilo

Se o usuário já selecionou o preset desejado, registre essa seleção durante o preflight
e não gere nenhum artefato de preview.

Caso contrário:

1. Pergunte qual sensação o deck deve criar: impressionado, energizado, focado,
   inspirado.
2. Gere **3 arquivos de preview de slide único** em `.design/slide-previews/`.
3. Cada preview deve ser autocontido, mostrar tipografia/cor/movimento claramente e
   ficar
   abaixo de aproximadamente 100 linhas de conteúdo de slide.
4. Pergunte ao usuário qual preview manter ou quais elementos misturar.

Use o guia de presets em [predefinições de estilo](STYLE_PRESETS.md) ao mapear clima
para estilo.

#### 4. Construir a Apresentação

Produza uma das opções:

- `presentation.html`
- `[presentation-name].html`

Use uma pasta `assets/` apenas quando o deck contiver imagens extraídas ou fornecidas
pelo usuário.

Estrutura obrigatória:

- seções semânticas de slide
- uma base CSS segura para viewport de [CSS base](BASE_CSS.md)
- propriedades customizadas de CSS para valores de tema
- uma classe de controlador de apresentação para navegação por teclado, roda do mouse e
  toque
- Intersection Observer para animações de revelação
- suporte a movimento reduzido

#### 5. Impor o Ajuste ao Viewport

Trate isto como um gate rígido.

Regras:

- todo `.slide` deve usar `height: 100vh; height: 100dvh; overflow: hidden;`
- toda tipografia e espaçamento devem escalar com `clamp()`
- quando o conteúdo não couber, divida em vários slides
- nunca resolva o overflow encolhendo o texto abaixo de tamanhos legíveis
- nunca permita barras de rolagem dentro de um slide

Use os limites de densidade em [predefinições de estilo](STYLE_PRESETS.md) e o bloco de
CSS obrigatório em
[CSS base](BASE_CSS.md).

#### 6. Validar

Verifique o deck finalizado nestes tamanhos:

- 1920x1080
- 1280x720
- 768x1024
- 375x667
- 667x375

Se a automação de navegador estiver disponível, use-a para verificar que nenhum slide
transborda e que a navegação por teclado funciona.

#### 7. Entregar

Antes do handoff:

- remova todo preview atribuível, a menos que o usuário o tenha selecionado
  explicitamente como
  entregável; a limpeza é concluída antes do sucesso
- abra o deck apenas quando o usuário pediu explicitamente e o abridor da plataforma
  selecionada passou no preflight
- resuma o caminho do arquivo, o preset usado, a contagem de slides e os pontos fáceis
  de customização do tema

Quando a abertura foi pedida explicitamente, use o dono do SO selecionado no preflight:

- macOS: `open file.html`
- Linux: `xdg-open file.html`
- Windows: `start "" file.html`

### Conversão de PPT / PPTX

Para conversão de PowerPoint:

1. Prefira `python3` com `python-pptx` para extrair texto, imagens e notas.
2. Se `python-pptx` não estiver disponível, pare com a dependência ausente. Uma
   invocação posterior
   pode prosseguir apenas depois que o usuário estabelecer um novo contrato aprovado.
3. Preserve a ordem dos slides, as notas do apresentador e os assets extraídos.
4. Após a extração, execute o mesmo workflow de seleção de estilo de uma nova
   apresentação.

Mantenha a conversão multiplataforma. Não dependa de ferramentas exclusivas de macOS
quando o Python pode fazer o
trabalho.

### Requisitos de Implementação

#### HTML / CSS

- Use CSS e JS inline, a menos que o usuário queira explicitamente um projeto de
  múltiplos arquivos.
- As fontes devem ser embutidas ou incluídas de outra forma no artefato autocontido
  validado;
  não introduza uma dependência de rede em runtime não declarada.
- Prefira fundos atmosféricos, hierarquia tipográfica forte e uma direção visual clara.
- Use formas abstratas, gradientes, grades, ruído e geometria em vez de ilustrações.

#### JavaScript

Inclua:

- navegação por teclado
- navegação por toque / swipe
- navegação pela roda do mouse
- indicador de progresso ou índice de slide
- gatilhos de animação de revelação ao entrar

#### Acessibilidade

- use estrutura semântica (`main`, `section`, `nav`)
- mantenha o contraste legível
- suporte navegação somente por teclado
- respeite `prefers-reduced-motion`

### Limites de Densidade de Conteúdo

Use estes máximos, a menos que o usuário peça explicitamente slides mais densos e a
legibilidade ainda
se mantenha:

| Tipo de slide     | Limite                                         |
| ----------------- | ---------------------------------------------- |
| Título            | 1 heading + 1 subtítulo + tagline opcional     |
| Conteúdo          | 1 heading + 4-6 bullets ou 2 parágrafos curtos |
| Grade de recursos | no máximo 6 cards                              |
| Código            | no máximo 8-10 linhas                          |
| Citação           | 1 citação + atribuição                         |
| Imagem            | 1 imagem limitada pelo viewport                |

### Antipadrões

- gradientes genéricos de startup sem identidade visual
- decks com fontes de sistema, a menos que intencionalmente editoriais
- longas paredes de bullets
- blocos de código que precisam de rolagem
- caixas de conteúdo com altura fixa que quebram em telas baixas
- funções CSS negadas inválidas como `-clamp(...)`

### Skills Relacionadas

- `react-patterns` para padrões de componente e interação em torno do deck
- `playwright-e2e` se você precisar de verificação automatizada de navegador para o deck
  final

### Checklist de Entregável

- a apresentação roda a partir de um arquivo local no navegador
- cada slide cabe no viewport sem rolagem
- o estilo é distintivo e intencional
- a animação é significativa, não ruidosa
- o movimento reduzido é respeitado
- caminhos de arquivo e pontos de customização são explicados no handoff
