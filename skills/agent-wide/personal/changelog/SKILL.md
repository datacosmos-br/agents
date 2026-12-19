---
name: changelog
description: "Transforma commits do git em changelog legível para usuários, com features e correções. USE FOR: preparar notas de release ou changelog para clientes."
license: unlicensed (attributed)
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-09-07","usage:on-demand"]'
---

# [S0019] Gerador de changelog

Esta skill transforma commits técnicos do git em changelogs polidos e amigáveis que seus
clientes e usuários realmente entendem e apreciam.

## Proveniência

- Origem: <https://github.com/ComposioHQ/awesome-claude-skills> (`changelog-generator`)
- Commit: `92568c1edaff1bde5371154f036d959346c145a8`
- Licença: unlicensed (attributed)

## Quando usar esta skill

- Preparar notas de release para uma nova versão
- Criar resumos semanais ou mensais de atualização do produto
- Documentar mudanças para clientes
- Escrever entradas de changelog para submissão em app store
- Gerar notificações de atualização
- Criar documentação interna de release
- Manter uma página pública de changelog/atualizações do produto

## O que esta skill faz

1. **Varre o histórico Git**: analisa commits de um período específico ou entre versões
2. **Categoriza mudanças**: agrupa commits em categorias lógicas (features, melhorias,
   correções, breaking changes, segurança)
3. **Traduz técnico → amigável**: converte commits de desenvolvedor em linguagem de
   cliente
4. **Formata profissionalmente**: cria entradas de changelog limpas e estruturadas
5. **Filtra ruído**: exclui commits internos (refatoração, testes etc.)
6. **Segue boas práticas**: aplica diretrizes de changelog e a voz da sua marca

## Como usar

### Uso básico

Do repositório do seu projeto:

```text
Crie um changelog dos commits desde o último release
```

```text
Gere o changelog de todos os commits da última semana
```

```text
Crie as notas de release da versão 2.5.0
```

### Com intervalo de datas específico

```text
Crie um changelog de todos os commits entre 1 e 15 de março
```

### Com diretrizes próprias

```text
Crie um changelog dos commits desde v2.4.0, usando minhas diretrizes
de changelog do CHANGELOG_STYLE.md
```

## Exemplo

**Usuário**: "Crie um changelog dos commits dos últimos 7 dias"

**Saída**:

```markdown
# Atualizações - Semana de 10 de março de 2024

## ✨ Novas features

- **Workspaces de time**: crie workspaces separados para projetos diferentes. Convide
  membros do time e mantenha tudo organizado.

- **Atalhos de teclado**: pressione ? para ver todos os atalhos disponíveis. Navegue
  mais rápido sem tocar no mouse.

## 🔧 Melhorias

- **Sync mais rápido**: arquivos agora sincronizam 2x mais rápido entre dispositivos
- **Busca melhor**: a busca agora inclui o conteúdo dos arquivos, não só os títulos

## 🐛 Correções

- Corrigido problema em que imagens grandes não subiam
- Resolvida confusão de fuso horário em posts agendados
- Corrigida a contagem do badge de notificações
```

**Inspirado por:** caso de uso de Manik Aggarwal na Lenny's Newsletter

## Dicas

- Rode da raiz do seu repositório git
- Especifique intervalos de data para changelogs focados
- Use seu CHANGELOG_STYLE.md para formatação consistente
- Revise e ajuste o changelog gerado antes de publicar
- Salve a saída direto em CHANGELOG.md

## Casos de uso relacionados

- Criar notas de release do GitHub
- Escrever descrições de atualização para app store
- Gerar e-mails de atualização para usuários
- Criar posts de anúncio em redes sociais
