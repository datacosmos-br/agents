## Abordagens de sumarização

Escolha a abordagem que corresponde ao tipo de conteúdo:

### Resumo executivo

Para documentos de negócio, relatórios, propostas e decks de estratégia.

**Estrutura:**

1. **Conclusão primeiro**: comece pela decisão, recomendação ou conclusão principal
2. **Métricas críticas**: inclua os 2-4 números que mais importam (receita, prazo,
   custo, impacto)
3. **Achados principais**: 3-5 pontos cobrindo o que foi descoberto ou decidido
4. **Riscos e preocupações**: o que pode dar errado, o que é incerto
5. **Próximos passos**: quem faz o quê até quando

**Padrão de exemplo:**

```text
**Recomendação:** [Uma frase com a decisão central]

**Métricas-chave:** [2-4 pontos de dados]

**Achados:**
- [Achado mais importante]
- [Segundo mais importante]
- [Terceiro]

**Riscos:** [1-2 riscos principais]

**Próximos passos:** [Ações com donos e prazos]
```

**Diretrizes para resumos executivos:**

- Use linguagem de negócio, não jargão técnico
- Toda frase deve ajudar o leitor a tomar uma decisão
- Para liderança: comece pela conclusão (a decisão, o pedido ou a mensagem principal),
  destaque resultados, riscos, contrapartidas, decisões e pedidos, mantenha todos os
  números e datas importantes, corte o detalhe operacional e deixe pedidos e
  recomendações explícitos e fáceis de executar, em parágrafos curtos ou tópicos enxutos
- Se você não consegue declarar a conclusão em uma frase, o material de origem pode
  estar pouco claro — sinalize isso
- Inclua números específicos, não qualificadores vagos ("a receita cresceu 23%", não "a
  receita cresceu significativamente")

### Resumo técnico

Para documentos técnicos, documentos de arquitetura, RFCs, revisões de código e
documentação.

**Estrutura:**

1. **Propósito**: Que problema isso resolve? Por que existe?
2. **Abordagem**: Como funciona em alto nível?
3. **Decisões principais**: Quais escolhas técnicas foram feitas e por quê?
4. **Dependências**: Do que isso depende? O que depende disso?
5. **Trade-offs**: O que foi ganho e o que foi sacrificado?
6. **Limitações**: Problemas conhecidos, restrições ou lacunas
7. **Perguntas abertas**: Decisões não resolvidas ou áreas que precisam de mais trabalho

**Diretrizes para resumos técnicos:**

- Preserve a precisão técnica — não simplifique termos que têm significados específicos
- Inclua decisões de arquitetura e sua justificativa
- Anote contratos de API, formatos de dados e pontos de integração
- Mencione características de desempenho se discutidas na fonte
- Sinalize mudanças que quebram compatibilidade ou requisitos de migração

### Resumo de pesquisa/acadêmico

Para papers de pesquisa, estudos, whitepapers e relatórios analíticos.

**Estrutura:**

1. **Pergunta de pesquisa**: O que estava sendo investigado?
2. **Metodologia**: Como o estudo foi conduzido? (breve)
3. **Achados principais**: Os 3-5 resultados mais importantes
4. **Importância**: Por que esses achados importam?
5. **Limitações**: O que o estudo não cobre ou não consegue provar
6. **Implicações**: O que deve mudar com base nesses achados?

**Diretrizes para resumos de pesquisa:**

- Distinga correlação de causalidade
- Inclua tamanhos de amostra e níveis de confiança quando disponíveis
- Anote se os resultados são estatisticamente significativos vs. praticamente
  significativos
- Preserve a nuance — não exagere os achados
- Sinalize se a metodologia tem limitações notáveis

### Resumo de conversa/reunião

Para notas de reunião, logs de chat, threads de e-mail e discussões.

**Estrutura:**

1. **Decisões tomadas**: O que foi acordado (seja específico)
2. **Itens de ação**: Quem está fazendo o quê até quando
3. **Pontos principais de discussão**: Os tópicos centrais debatidos
4. **Divergências**: Onde as pessoas diferiram e como foi resolvido (ou não)
5. **Perguntas abertas**: O que ainda precisa ser decidido
6. **Estacionamento**: Tópicos levantados mas adiados

**Diretrizes para resumos de conversa:**

- Atribua decisões e itens de ação a pessoas específicas
- Capture o "porquê" por trás das decisões, não apenas o "o quê"
- Anote quando o consenso foi alcançado vs. quando uma decisão foi imposta
- Inclua prazos e compromissos
- Sinalize qualquer coisa que pareceu não resolvida ou controversa

### Resumo de código/changelog

Para diffs de código, pull requests, notas de versão e changelogs.

**Estrutura:**

1. **O que mudou**: Descrição em alto nível das mudanças
2. **Por quê**: A motivação (correção de bug, funcionalidade, refatoração, desempenho)
3. **Impacto**: O que usuários/desenvolvedores vão notar
4. **Mudanças que quebram compatibilidade**: Qualquer coisa que exija migração ou
   adaptação
5. **Detalhes notáveis**: Escolhas de implementação interessantes ou ressalvas

**Diretrizes para resumos de código:**

- Comece pelo impacto para o usuário, não por detalhes de implementação
- Agrupe mudanças relacionadas
- Distinga entre correções de bug, funcionalidades e mudanças internas
- Destaque mudanças que quebram compatibilidade com proeminência
- Anote se testes foram adicionados ou atualizados

## Princípios centrais
