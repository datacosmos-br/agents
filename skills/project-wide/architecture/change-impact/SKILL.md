---
name: change-impact
description: "Mede a superfície de impacto antes de mudar código, dados, interfaces ou governança e reconcilia com o diff depois. USE FOR: mudança entre módulos, migração de dados, autenticação, interface pública, raio de explosão, risco de rollback. DO NOT USE FOR: correção local já revisada ou mapeamento estrutural puro."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-18","usage:on-demand"]'
---

# Impacto de mudança

Antes de alterar, prove o que a mudança alcança a partir de dependências reais e da
documentação vigente; depois, compare o diff entregue com o impacto planejado. A
skill é somente leitura: não escreve arquivo, não executa migração e não decide.

## Quando ativar

- Mudança entre módulos, interface pública, autenticação, schema, dados migrados,
  deploy ou rollback.
- Pedido de "raio de explosão", risco, consumidores afetados ou pré-checagem de
  uma alteração de governança (regra, skill, ADR, configuração).
- Depois de implementar, quando o diff real precisa ser conferido contra o plano.

## Quando não ativar

- Correção local já revisada: siga `$code-review`.
- Mapeamento estrutural puro de código: siga `$crg`.
- Decisão de arquitetura a registrar: `$arch-docs` é o dono do ADR.

## Roteamento

1. Reúna o pedido e as fontes: documentação do projeto, ADRs e o código na ponta.
2. Mapeie por evidência, nunca por nome de diretório ou intuição.
3. Classifique cada item como afetado (com prova), sem impacto (com motivo) ou
   não verificado (com o que falta).
4. Entregue a tabela curta por área e, após a mudança, a reconciliação com o diff.

O procedimento completo está em [procedure](references/procedure.md).
