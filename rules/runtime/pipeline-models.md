---
description: Agentes usam só modelos propagados pelo pipeline; o roteamento serve o que os provedores servem; nenhuma lista fixa de modelos
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0015] Modelos do pipeline

Um agente, superfície ou projeção seleciona um modelo só da geração que o pipeline de
modelos publicou; nada nomeia um modelo que o pipeline não propagou. O consumidor de
roteamento roteia exatamente os modelos que os provedores configurados servem agora: um
modelo servido é resolvido e roteado, nunca descartado porque um catálogo não o
descreve, e um modelo que um provedor deixa de servir sai do roteamento na próxima
geração. Nenhum código, configuração, template, teste ou documento mantém lista, default
ou tabela de prefixos fixa de identificadores de modelo; identidade e seleção de modelo
vêm só do inventário vivo dos provedores através do pipeline. Evidência registrada (logs
capturados, fixtures que os reproduzem, planos datados) pode citar um identificador que
observou; nunca seleciona um.

O AI Hub publica direto no proxy que serve e projeta configuração de agente só depois
que a leitura de runtime confirma a geração. O proxy a serve e é dono das operações de
conta. Interfaces de gestão não publicam nem substituem a geração.

A sondagem do pipeline nunca gasta a cota de um provedor mais rápido que seu orçamento
declarado: evidência é reutilizada até o inventário ou uma credencial mudar, a saúde de
rota vem dos próprios sinais de cota e cooldown do proxy, e uma sonda é uma requisição
mínima por modelo, protocolo e domínio de cota. Nenhuma opção fast, priority ou
service-tier é projetada para qualquer agente, e um free tier serve só o agente que seu
provedor nomeia. Cada agente consumidor recebe rotas dedicadas nos protocolos OpenAI e
Anthropic, e todo consumidor, incluindo testes e servidores de memória, nomeia uma rota
da configuração, nunca o modelo real. Um modelo local compartilhado serve só os
consumidores que o operador nomeia, pelo proxy, com sua taxa e threads declaradas na
configuração. Enquanto a decisão temporária de free tier do operador valer, o proxy
admite só modelos free tier de contas free.

Variantes de acelerador ficam fora do escopo de roteamento do pipeline por padrões
declarados na configuração do pipeline, nunca por lista fixa no texto ou no código; os
modelos servidos continuam roteáveis pelo proxy. A configuração é a única dona dos
padrões e das exceções nomeadas, e esta regra não mantém identificadores nem prefixos.
