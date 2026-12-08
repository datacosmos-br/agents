---
name: skill-share
description: "Empacota uma skill como bundle compartilhável, sem credenciais. USE FOR: criar, validar, empacotar, exportar ou compartilhar uma skill com outra pessoa, ambiente ou canal do time."
license: unlicensed (attributed)
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-09-07","usage:on-demand"]'
---

## Quando usar esta skill

Use esta skill quando precisar:

- **Criar novas skills de agente** com estrutura e metadados adequados
- **Gerar pacotes de skill** prontos para distribuição
- **Compartilhar automaticamente skills criadas** em canais Slack para visibilidade do time
- **Validar a estrutura da skill** antes de compartilhar
- **Empacotar e distribuir** skills para seu time

Use também quando:

- **O usuário diz que quer criar/compartilhar a skill dele**

Esta skill é ideal para:

- Criar skills como parte de workflows de time
- Construir ferramentas internas que precisam de criação de skill + notificação ao time
- Automatizar o pipeline de desenvolvimento de skills
- Criação colaborativa de skills com notificações ao time

## Proveniência

- Origem: <https://github.com/ComposioHQ/awesome-claude-skills> (`skill-share`)
- Commit: `92568c1edaff1bde5371154f036d959346c145a8`
- Licença: unlicensed (attributed)

## Recursos principais

### 1. Criação de skill

- Cria diretórios de skill estruturados corretamente com SKILL.md
- Gera diretórios padronizados scripts/, references/ e assets/
- Auto-gera frontmatter YAML com os metadados exigidos
- Impõe convenções de nome (hyphen-case)

### 2. Validação de skill

- Valida o formato do SKILL.md e os campos exigidos
- Checa convenções de nome
- Garante completude dos metadados antes do empacotamento

### 3. Empacotamento de skill

- Cria arquivos zip distribuíveis
- Inclui todos os assets e documentação da skill
- Roda validação automaticamente antes do empacotamento

### 4. Integração com Slack via Rube

- Envia automaticamente informações da skill criada para canais Slack designados
- Compartilha metadados da skill (nome, descrição, link)
- Posta resumo da skill para descoberta do time
- Fornece links diretos para os arquivos da skill

## Como funciona

1. **Inicialização**: forneça nome e descrição da skill
2. **Criação**: o diretório da skill é criado com estrutura adequada
3. **Validação**: os metadados da skill são validados quanto à correção
4. **Empacotamento**: a skill é empacotada num formato distribuível
5. **Notificação no Slack**: os detalhes da skill são postados no canal Slack do seu time

## Exemplo de uso

```text
Quando você pede ao runtime de agente para criar uma skill chamada "pdf-analyzer":
1. Cria /skill-pdf-analyzer/ com template SKILL.md
2. Gera diretórios estruturados (scripts/, references/, assets/)
3. Valida a estrutura da skill
4. Empacota a skill como arquivo zip
5. Posta no Slack: "Nova skill criada: pdf-analyzer - Análise e extração avançada de PDFs"
```

## Integração com Rube

Esta skill usa Rube para:

- **SLACK_SEND_MESSAGE**: posta informações da skill nos canais do time
- **SLACK_POST_MESSAGE_WITH_BLOCKS**: compartilha metadados ricos e formatados da skill
- **SLACK_FIND_CHANNELS**: descobre canais-alvo para anúncios de skill

## Requisitos

- Conexão de workspace Slack via Rube
- Acesso de escrita ao diretório de criação de skill
- Python 3.7+ para os scripts de criação de skill
- Canal Slack alvo para notificações de skill
