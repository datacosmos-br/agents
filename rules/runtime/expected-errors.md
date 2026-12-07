---
description: Erros conhecidos ou esperados são tratados no serviço/CLI, sem silenciar e sem abortar
capsule_summary: |
  Erro conhecido ou esperado é reportado com motivo e não aborta o programa; só
  falha real e grave aborta. O dono do registro é `u`, com
  `u.trace|debug|info|warning|error|fatal` (não `u.Cli.logging`): WARNING é aviso
  sem impacto, ERROR é falha recuperada por regras, FATAL aborta o processo,
  INFO é chamada normal, DEBUG é entrada de handler e diagnóstico, TRACE é
  debug + stack da exceção. Componentes globais de apoio a diagnóstico registram
  automaticamente. O tratamento fica no serviço/CLI; a API propaga conforme o uso.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:both"]'
---

# Erros conhecidos ou esperados

Operador, 2026-12-07: erro conhecido ou esperado — timeout do provedor,
dependência ausente, formato não suportado, modelo ou tier indisponível, entrada
inválida — é tratado pelo serviço e pelo CLI: reportado com motivo, nunca
silenciado, e não aborta o programa. O que está saudável continua e o tratado
entra no resumo. Só falha real e grave aborta, com causa e exit ≠ 0.

## Níveis de registro

O dono do registro é `u`, com `u.trace|debug|info|warning|error|fatal`; **não use
`u.Cli.logging`**:

- **WARNING** — mero aviso de algo errado sem impacto no funcionamento.
- **ERROR** — falha recuperada pelas regras.
- **FATAL** — ação que aborta o processo.
- **INFO** — chamadas normais e informativas.
- **DEBUG** — entrada de cada handler, com as informações importantes do caso.
- **TRACE** — DEBUG mais o stack trace; toda chamada de log que carrega uma
  exceção inclui o stack.

Componentes globais de apoio a diagnóstico (MCP, hooks, serviços e CLI) fazem
**auto logging**: registram a própria operação e a causa de qualquer falha sem que
o chamador precise instrumentar cada ponto.

## Regras gerais de erro

- O tratamento fica sempre no serviço ou no CLI; a API propaga conforme o local
  de uso.
- Traceback cru na tela e falha engolida são defeitos.
- Recusa, gate vermelho ou entrada não confiável nunca viram sucesso.
- Cada operação tem um caminho e cada escrita é inteira.
- Só o dono ou o supervisor interrompe processo.
- Failover declarado entre candidatos saudáveis é o caminho; trocar de abordagem
  após condição desconhecida é fallback.
- Hook vincula como gate, mesmo errado, até o dono corrigir: faça o exigido no
  turno; nada o pula ou contorna.
- O que só o operador concede é pedido uma vez, com evidência; o desbloqueado
  continua.
