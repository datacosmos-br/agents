# Procedimento de Deep Research

## Deep Research

Produza relatórios de pesquisa completos e citados a partir de múltiplas fontes web usando as
ferramentas MCP firecrawl e exa.

### Quando ativar

- O usuário pede para pesquisar qualquer tópico a fundo
- Análise competitiva, avaliação de tecnologia ou dimensionamento de mercado
- Due diligence sobre empresas, investidores ou tecnologias
- Qualquer pergunta que exija síntese de múltiplas fontes
- O usuário diz "research", "deep dive", "investigate" ou "qual é o estado atual de"

### Pré-verificação das ferramentas de pesquisa

Selecione a toolchain de pesquisa declarada completa antes de buscar. Valide toda
capacidade exigida de busca, crawl, autenticação e publicação antes da primeira chamada de
rede. Firecrawl e Exa são suportados quando o ambiente ativo os declara; a falha de qualquer
ferramenta selecionada interrompe a pesquisa sem trocar para outro provedor ou conjunto
reduzido de fontes.

### Workflow

#### Passo 1: Entenda o objetivo

Faça 1-2 perguntas de esclarecimento rápidas:

- "Qual é o seu objetivo — aprender, tomar uma decisão ou escrever algo?"
- "Algum ângulo ou profundidade específica que você quer?"

Se o usuário disser "só pesquise", prossiga com o escopo declarado na solicitação e
divulgue suposições de baixo risco. Faça uma pergunta direcionada antes que qualquer entrada
crítica para a decisão ausente possa mudar o resultado da pesquisa.

#### Passo 2: Planeje a pesquisa

Divida o tópico em 3-5 subperguntas de pesquisa. Exemplo:

- Tópico: "Impacto da IA na saúde"
  - Quais são as principais aplicações de IA na saúde hoje?
  - Quais desfechos clínicos foram medidos?
  - Quais são os desafios regulatórios?
  - Quais empresas lideram esse espaço?
  - Qual é o tamanho de mercado e a trajetória de crescimento?

#### Passo 3: Execute busca multi-fonte

Para cada subpergunta, use toda ferramenta de busca selecionada na pré-verificação:

**Com firecrawl:**

```text
firecrawl_search(query: "<sub-question keywords>", limit: 8)
```

**Com exa:**

```text
web_search_exa(query: "<sub-question keywords>", numResults: 8)
web_search_advanced_exa(query: "<keywords>", numResults: 5, startPublishedDate: "2025-01-01")
```

**Estratégia de busca:**

- varie as consultas até cada faceta crítica para a decisão ter evidência autoritativa
- misture tipos de fonte só quando o briefing da decisão exigir
- Priorize: acadêmico, oficial, notícia de reputação > blogs > fóruns

#### Passo 4: Leia a fundo as fontes-chave

Para as URLs mais promissoras, busque o conteúdo completo:

**Com firecrawl:**

```text
firecrawl_scrape(url: "<url>")
```

**Com exa:**

```text
crawling_exa(url: "<url>", tokensNum: 5000)
```

Leia a fundo toda fonte que sustente uma afirmação crítica para a decisão. Não dependa apenas
de snippets de busca nem pare em uma cota arbitrária de fontes.

#### Passo 5: Sintetize e escreva o relatório

Estruture o relatório:

```markdown
# [Topic]: Research Report

_Generated: [date] | Sources: [N] | Confidence: [High/Medium/Low]_

## Executive Summary

[3-5 sentence overview of key findings]

## 1. [First Major Theme]

[Findings with inline citations]

- Key point ([Source Name](url))
- Supporting data ([Source Name](url))

## 2. [Second Major Theme]

...

## 3. [Third Major Theme]

...

## Key Takeaways

- [Actionable insight 1]
- [Actionable insight 2]
- [Actionable insight 3]

## Sources

1. [Title](url) — [one-line summary]
2. ...

## Methodology

Searched [N] queries across web and news. Analyzed [M] sources. Sub-questions
investigated: [list]
```

#### Passo 6: Entregue

- **Tópicos curtos**: publique o relatório completo no chat
- **Relatórios longos**: publique um arquivo só quando o usuário solicitou um destino
  validado; caso contrário, entregue o relatório completo na resposta autorizada

### Regras de qualidade

1. **Toda afirmação precisa de uma fonte.** Nenhuma asserção sem fonte.
2. **Referência cruzada.** Se só uma fonte diz, sinalize como não verificado.
3. **Recência importa.** Prefira fontes dos últimos 12 meses.
4. **Reconheça lacunas.** Se você não conseguiu boa informação sobre uma subpergunta, diga.
5. **Sem alucinação.** Se você não sabe, diga "dados insuficientes encontrados".
6. **Separe fato de inferência.** Rotule estimativas, projeções e opiniões claramente.

### Exemplos

```text
"Research the current state of nuclear fusion energy"
"Deep dive into Rust vs Go for backend services in 2026"
"Research the best strategies for bootstrapping a SaaS business"
"What's happening with the US housing market right now?"
"Investigate the competitive landscape for AI code editors"
```
