---
name: artifacts
description: "Constrói artefatos frontend HTML com sidebar, roteamento no cliente e inventário. USE FOR: pedirem um artefato HTML interativo ou página autocontida para visualizar ou compartilhar."
license: Apache-2.0
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-09-07","usage:on-demand"]'
---

# [S0016] Construtor de artefatos

Para construir artefatos frontend HTML poderosos, siga estes passos:

1. Inicialize o repositório frontend com `scripts/init-artifact.sh`
2. Desenvolva seu artefato editando o código gerado
3. Empacote todo o código num único arquivo HTML com `scripts/bundle-artifact.sh`
4. Mostre o artefato ao usuário
5. (Opcional) Teste o artefato

**Stack**: React 18 + TypeScript + Vite + Parcel (empacotamento) + Tailwind CSS +
shadcn/ui

## Proveniência

- Origem: <https://github.com/ComposioHQ/awesome-claude-skills> (`artifacts-builder`)
- Commit: `92568c1edaff1bde5371154f036d959346c145a8`
- Licença: Apache-2.0

## Diretrizes de design e estilo

MUITO IMPORTANTE: para evitar o que costuma ser chamado de "AI slop", evite layouts
excessivamente centralizados, gradientes roxos, cantos arredondados uniformes e a fonte
Inter.

## Início rápido

### Passo 1: inicialize o projeto

Rode o script de inicialização para criar um novo projeto React:

```bash
ai-hub run -- bash scripts/init-artifact.sh <project-name>
cd <project-name>
```

Isto cria um projeto totalmente configurado com:

- ✅ React + TypeScript (via Vite)
- ✅ Tailwind CSS 3.4.1 com sistema de tema shadcn/ui
- ✅ Aliases de path (`@/`) configurados
- ✅ 40+ componentes shadcn/ui pré-instalados
- ✅ Todas as dependências Radix UI incluídas
- ✅ Parcel configurado para empacotamento (via .parcelrc)
- ✅ Compatibilidade Node 18+ (detecta e fixa a versão do Vite)

### Passo 2: desenvolva seu artefato

Para construir o artefato, edite os arquivos gerados. Veja **Tarefas comuns de
desenvolvimento** abaixo para orientação.

### Passo 3: empacote num único arquivo HTML

Para empacotar o app React num único artefato HTML:

```bash
ai-hub run -- bash scripts/bundle-artifact.sh
```

Isto cria `bundle.html` — um artefato autocontido com todo JavaScript, CSS e dependências
inline. Este arquivo pode ser compartilhado diretamente em sessões de agente que suportam
artefatos.

**Requisitos**: seu projeto precisa ter um `index.html` no diretório raiz.

**O que o script faz**:

- Instala dependências de empacotamento (parcel, @parcel/config-default,
  parcel-resolver-tspaths, html-inline)
- Cria a config `.parcelrc` com suporte a alias de path
- Constrói com Parcel (sem source maps)
- Faz inline de todos os assets num único HTML usando html-inline

### Passo 4: compartilhe o artefato com o usuário

Por fim, compartilhe o arquivo HTML empacotado na conversa com o usuário para que ele o
veja como artefato.

### Passo 5: testar/visualizar o artefato (opcional)

Nota: este passo é completamente opcional. Só execute se necessário ou pedido.

Para testar/visualizar o artefato, use as ferramentas disponíveis (incluindo outras
skills ou ferramentas nativas como Playwright ou Puppeteer). Em geral, evite testar o
artefato de antemão, pois adiciona latência entre o pedido e a visualização do artefato
final. Teste depois, após apresentar o artefato, se pedido ou se surgirem problemas.

## Referência

- **Componentes shadcn/ui**: <https://ui.shadcn.com/docs/components>
