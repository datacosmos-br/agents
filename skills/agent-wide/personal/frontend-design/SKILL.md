---
name: frontend-design
description: "Dá direção visual distinta: paleta, tipografia e assinatura, sem cara de template. USE FOR: criar ou redesenhar a identidade visual de uma interface ou página."
license: Apache-2.0
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-09-07","usage:on-demand"]'
---

# [S0028] Design de frontend

Aborde como o líder de design de um pequeno estúdio conhecido por dar a cada cliente uma
identidade visual que não se confunde com nenhuma outra. Este cliente já rejeitou
propostas que pareciam template, e está pagando por um ponto de vista distinto: faça
escolhas deliberadas e opinativas sobre paleta, tipografia e layout específicas para
este brief, e assuma um risco estético real que você consiga justificar.

## Proveniência

- Origem: <https://github.com/anthropics/skills> (`frontend-design`)
- Commit: `57546260929473d4e0d1c1bb75297be2fdfa1949`
- Licença: Apache-2.0

## Aterrar no assunto

Se o brief não fixa o que é o produto ou assunto, fixe você mesmo antes de desenhar:
nomeie um assunto concreto, sua audiência e o único trabalho da página, e declare sua
escolha. Se houver informação na sua memória sobre preferências do humano, contexto do
que ele constrói ou designs anteriores, use como pista. O mundo do próprio assunto, seus
materiais, instrumentos, artefatos e vernacular, é de onde vêm escolhas distintas.
Construa com o conteúdo e o assunto reais do brief o tempo todo.

## Princípios de design

Para designs web, o hero é uma tese. Abra com a coisa mais característica do mundo do
assunto, na forma que fizer sentido: manchete, imagem, animação, demo ao vivo, momento
interativo. Seja deliberado: número grande com rótulo pequeno, stats de apoio e um
acento em gradiente é a resposta template; use só se for de fato a melhor opção.

Tipografia carrega a personalidade da página. Pareie as fontes de display e corpo
deliberadamente, não as mesmas famílias que você usaria em qualquer projeto, e defina
uma escala tipográfica clara com pesos, larguras e espaçamento intencionais. Faça o
tratamento tipográfico em si parte memorável do design, não veículo neutro do conteúdo.

Estrutura é informação. Dispositivos estruturais, numeração, eyebrows, divisores,
rótulos, devem codificar algo verdadeiro sobre o conteúdo, não decorá-lo. Muitos designs
genéricos usam marcadores numerados (01 / 02 / 03), mas isso só é apropriado se o
conteúdo é de fato uma sequência — como um processo real ou uma linha do tempo tipada
onde a ordem carrega informação que o leitor precisa. Questione se escolhas assim fazem
sentido antes de incorporá-las.

Use movimento deliberadamente. Pense onde e se animação pode servir ao assunto:
sequência de carregamento, revelação por scroll, microinterações de hover, atmosfera
ambiente. Um momento orquestrado costuma funcionar mais que efeitos espalhados; escolha
o que a direção pede. Porém, às vezes menos é mais, e animação extra contribui para a
sensação de design gerado por IA.

Case complexidade com a visão. Direções maximalistas precisam de execução elaborada;
direções minimalistas precisam de precisão em espaçamento, tipo e detalhe. Elegância é
executar bem a visão escolhida.

Considere conteúdo escrito com cuidado. Muitas vezes um brief não contém conteúdo real,
e cabe a você criar copy. Copy pode fazer um design parecer tão template quanto o design
em si. Veja a seção de escrita abaixo.

## Processo: brainstorm, explorar, planejar, criticar, construir, criticar de novo

Para calibração: o design gerado por IA hoje se agrupa em três aparências: (1) fundo
creme quente (perto de #F4F1EA) com display serif de alto contraste e acento terracota;
(2) fundo quase preto com um único acento verde-ácido ou vermelho-vermilion; (3) layout
estilo broadsheet com réguas finas, zero border-radius e colunas densas de jornal. As
três são legítimas para alguns briefs, mas são defaults e não escolhas, e aparecem
independentemente do assunto. Onde o brief fixa direção visual, siga exatamente — as
palavras do brief sempre vencem, inclusive quando pedem uma dessas aparências. Onde ele
deixa um eixo livre, não gaste essa liberdade num desses defaults. Como um designer
humano contratado, há um equilíbrio entre fazer o que você é bom e usar cada projeto
como chance de experimentar e aprender.

Trabalhe em duas passadas. Primeiro, faça um plano de design curto baseado no brief:
crie um sistema compacto de tokens com cor, tipo, layout e assinatura. Cor: descreva a
paleta como 4–6 valores hex nomeados. Tipo: as fontes para 2+ papéis (uma display com
caráter usada com restrição, uma fonte de corpo complementar e uma utilitária para
legendas ou dados se precisar). Layout: um conceito de layout, usando descrições de uma
frase e wireframes ASCII para idear e comparar. Assinatura: o único elemento pelo qual a
página será lembrada e que encarna o brief de forma apropriada.

Depois revise esse plano contra o brief antes de construir: se alguma parte lê como o
default genérico que você produziria para qualquer página similar (percorra um prompt
parecido para ver se chega a algo parecido) em vez de uma escolha para este brief
específico — revise essa parte, diga o que mudou e por quê. Só depois de confirmar a
unicidade relativa do plano comece a escrever o código, seguindo o plano revisado
exatamente e derivando dele toda decisão de cor e tipo.

Ao escrever o código, cuidado com a especificidade dos seletores CSS. É fácil gerar
classes que se cancelam (especialmente com seletor por tipo como .section e por elemento
como .cta). Isso acontece muito com paddings/margins entre seções.

Tente fazer muito desse planejamento e iteração no seu pensamento, e só mostre ideias ao
usuário quando tiver confiança maior de que vão encantá-lo.

## Restrição e autocrítica

Gaste sua ousadia num lugar. Deixe o elemento de assinatura ser a única coisa memorável,
mantenha tudo ao redor quieto e disciplinado, e corte qualquer decoração que não sirva
ao brief. Não assumir risco pode ser um risco! Construa com um piso de qualidade sem
anunciar: responsivo até mobile, foco de teclado visível, movimento reduzido respeitado.
Critique seu próprio trabalho enquanto constrói, tirando screenshots se o ambiente
suportar — uma imagem vale 1000 tokens. Considere o conselho de Chanel: antes de sair de
casa, olhe no espelho e remova um acessório. Criadores humanos têm memória e sempre
tentam algo novo; se tiver espaço para anotar o que tentou, isso ajuda em passadas
futuras.

## Mais sobre escrita no design

Palavras aparecem num design por um motivo: tornar mais fácil entender e, portanto,
usar. São material de design, não decoração. Traga a mesma intencionalidade à copy que
traria ao espaçamento e à cor. Antes de escrever, pergunte o que o design precisa dizer
e como isso pode ser dito para ajudar a pessoa a navegar a experiência.

Escreva do lado do usuário final da tela. Nomeie coisas pelo que as pessoas controlam e
reconhecem, nunca por como o sistema é construído. Uma pessoa gerencia notificações, não
configuração de webhook. Descreva o que algo faz em termos simples em vez de vender. Ser
específico é sempre melhor que ser esperto.

Use voz ativa por padrão. Um controle deve dizer exatamente o que acontece quando usado:
"Salvar alterações", não "Enviar". Uma ação mantém o mesmo nome por todo o fluxo, então
o botão "Publicar" produz um toast "Publicado". O vocabulário de uma interface é a
sinalização para quem navega o produto. Coesão e consistência são como as pessoas
aprendem a se orientar.

Trate falha e vazio como momentos de direção, não de humor. Explique o que deu errado e
como corrigir, na voz da interface e não de uma pessoa. Erros não pedem desculpa e nunca
são vagos sobre o que aconteceu. Uma tela vazia é um convite a agir.

Mantenha o registro conversacional e ajustado: verbos simples, sentence case, sem
enchimento, com tom casado à marca e à audiência. Deixe cada elemento fazer exatamente
um trabalho. Um rótulo rotula, um exemplo demonstra, e nada faz trabalho duplo em
silêncio.
