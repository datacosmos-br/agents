---
description: Erros conhecidos ou esperados são tratados no serviço/CLI, sem silenciar e sem abortar
capsule_summary: |
  Erro conhecido ou esperado é reportado com motivo e não aborta o programa; só
  falha real e grave aborta. O registro usa u.trace/debug/info/warning/error/fatal:
  WARNING é aviso sem impacto, ERROR é falha recuperada por regras, FATAL aborta
  o processo. O
  tratamento fica no serviço/CLI; a API propaga conforme o uso.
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

O registro usa `u.trace`, `u.debug`, `u.info`, `u.warning`, `u.error` e `u.fatal`:

- **WARNING** — mero aviso de algo errado sem impacto no funcionamento.
- **ERROR** — falha recuperada pelas regras.
- **FATAL** — ação que aborta o processo.
- **INFO** — chamadas normais e informativas.
- **DEBUG** — entrada de todo handler e informações importantes.
- **TRACE** — DEBUG + stack trace; toda exceção registrada em qualquer nível
  inclui o stack.

Componentes globais de apoio a diagnóstico registram automaticamente, nos níveis
acima, para que o rastro exista antes do incidente.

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
