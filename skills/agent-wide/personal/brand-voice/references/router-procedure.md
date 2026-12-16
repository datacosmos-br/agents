# Brand Voice — Procedimento

Construa um perfil de voz durável a partir de material de origem real e depois use esse
perfil
em todo lugar, em vez de rederivar o estilo do zero ou cair no texto genérico de IA.

## Quando ativar

- o usuário quer conteúdo ou outreach em uma voz específica
- escrever para X, LinkedIn, e-mail, posts de lançamento, threads ou atualizações de
  produto
- adaptar o tom de um autor conhecido entre canais
- a faixa de conteúdo existente precisa de um sistema de estilo reutilizável em vez de
  mímica pontual

## Prioridade de fontes

Use o conjunto de fontes reais mais forte disponível, nesta ordem:

1. posts e threads originais recentes no X
2. artigos, ensaios, memos, notas de lançamento ou newsletters
3. e-mails de outbound reais ou DMs que funcionaram
4. docs de produto, changelogs, enquadramento de README e copy do site

Não use exemplares genéricos de plataforma como material de origem.

## Workflow de coleta

1. Exija um conjunto de fontes representativo antes de produzir um perfil; evidência
   ausente
   bloqueia a criação do perfil em vez de selecionar exemplos genéricos.
2. Reúna de 5 a 20 amostras representativas quando disponíveis.
3. Prefira material recente ao antigo, a menos que o usuário diga que a escrita mais
   velha é
   mais canônica.
4. Separe "voz pública de lançamento" de "voz de trabalho privada" se o conjunto de
   fontes
   claramente se dividir.
5. Use `x-api` só quando selecionado antes da coleta e se sua disponibilidade e
   autorização
   passarem na pré-verificação; sua falha encerra a coleta.
6. Se a copy do site importar, inclua o site atual do produto e o enquadramento do
   repositório.

## O que extrair

- ritmo e comprimento de frase
- compressão vs explicação
- normas de capitalização
- uso de parênteses
- frequência e propósito de perguntas
- quão afiadas as afirmações são feitas
- com que frequência números, mecanismos ou recibos aparecem
- como as transições funcionam
- o que o autor nunca faz

## Contrato de saída

Produza um bloco `VOICE PROFILE` reutilizável que skills downstream possam consumir
diretamente. Use o esquema em [perfil de voz](voice-profile-schema.md).

Mantenha o perfil estruturado e curto o bastante para reutilizar no contexto da sessão.
O ponto
não é crítica literária. O ponto é reuso operacional.

## Proibições rígidas

Exclua e reescreva qualquer um destes:

- ganchos de curiosidade falsos
- "not X, just Y"
- "no fluff"
- minúsculas forçadas
- cadência de thought-leader do LinkedIn
- perguntas isca
- "Excited to share"
- enchimento genérico de jornada de fundador
- parênteses cafonas

## Regras de persistência

- Reutilize um `VOICE PROFILE` confirmado apenas enquanto seu conjunto de fontes
  declarado
  permanecer atual para a tarefa.
- Se o usuário pedir um artefato durável, valide o destino e complete o perfil antes de
  publicá-lo atomicamente no local solicitado no workspace.
- Não crie arquivos rastreados pelo repositório que armazenem impressões digitais de voz
  pessoal, a menos que o usuário peça isso explicitamente.

## Uso downstream

Use esta skill antes ou dentro de:

- `content-engine`
- `crosspost`
- redação de artigo ou de lançamento
- outbound frio ou morno em X, LinkedIn e e-mail

Se outra skill tiver uma seção de captura de voz incompleta, esta skill permanece a
única
dona canônica do perfil.
