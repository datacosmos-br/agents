---
description: Erros conhecidos ou esperados são tratados no serviço/CLI, sem silenciar e sem abortar; o registro usa u.trace|debug|info|warning|error|fatal
capsule_summary: |
  Erro conhecido ou esperado é reportado com motivo e não aborta o programa; só
  falha real e grave aborta. O registro usa a superfície nativa `u`: `u.trace`
  é DEBUG com pilha, `u.debug` detalha entradas e diagnóstico, `u.info` registra
  chamadas normais, `u.warning` é aviso sem impacto, `u.error` é falha recuperada
  por regras e `u.fatal` aborta o processo. Componentes globais de diagnóstico
  registram automaticamente. O tratamento fica no serviço/CLI; a API propaga
  conforme o uso.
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

O registro usa a superfície nativa `u`, com um método por nível:

- **`u.trace`** — DEBUG com a pilha de chamadas (trace stack); use em entradas de
  handler e no diagnóstico profundo. Se houver exceção, o traceback acompanha o
  registro em todos os níveis.
- **`u.debug`** — detalhe de diagnóstico; toda entrada de handler registra as
  informações importantes para diagnosticar a chamada.
- **`u.info`** — chamadas normais e informativas.
- **`u.warning`** — mero aviso de algo errado sem impacto no funcionamento.
- **`u.error`** — falha recuperada pelas regras.
- **`u.fatal`** — ação que aborta o processo.

`u.Cli.logging`, um logger paralelo, `print` ou escrita direta em `sys.stderr`
não são donos do registro.

Componentes globais de apoio a diagnóstico registram automaticamente em DEBUG e
TRACE; o chamador não repete o registro que o componente já emite.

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
