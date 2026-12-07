---
description: Execução e diagnóstico da lei de erros no serviço e CLI
capsule_summary: |
  Execução da lei 8 de rules/law.md: diagnóstico, gates, escrita, failover,
  pedidos ao operador e resumo. Cenários: timeout do provedor, dependência
  ausente, formato não suportado, modelo ou tier indisponível e entrada inválida.
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","route:both"]'
---

# Execução e diagnóstico de erros conhecidos ou esperados

A [lei 8](../law.md) rege tratamento, propagação, registro, severidade e interrupção.

## Diagnóstico

- TRACE é DEBUG com pilha de chamadas, nas entradas de handler e no diagnóstico profundo.
- DEBUG registra informações importantes para diagnóstico em toda entrada de handler.
- INFO registra chamadas normais e informativas.

Se houver exceção, preserve a causa e o traceback originais no registro em qualquer nível;
sem traceback cru na tela fora do verboso ou log. Componentes globais de diagnóstico
registram automaticamente em DEBUG/TRACE; o chamador não repete esse registro.
Logger paralelo, `print` ou escrita direta em `sys.stderr` não são donos do registro.

## Execução

Nunca silencie nem converta recusa, gate vermelho ou entrada não confiável em sucesso:
corrija no dono. Cada operação tem um caminho e cada escrita é inteira. Failover
declarado entre candidatos saudáveis é o caminho; trocar abordagem após condição
desconhecida é fallback. Hook vincula como gate, mesmo errado, até o dono corrigir:
cumpra no turno, sem pular ou contornar. O que só o operador concede é pedido uma
vez, com evidência; o desbloqueado continua.
O saudável continua conforme as regras declaradas. No resumo, informe motivo e
estado, incluindo o que permaneceu saudável e prosseguiu conforme a regra aplicada.

Os cenários de uso incluem:

- Timeout do provedor.
- Dependência ausente.
- Formato não suportado.
- Modelo indisponível.
- Tier indisponível.
- Entrada inválida.
