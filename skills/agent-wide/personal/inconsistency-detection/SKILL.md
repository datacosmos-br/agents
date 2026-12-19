---
name: inconsistency-detection
description: "Localiza contradições, números incompatíveis e afirmações conflitantes no material fornecido, com o trecho de evidência. USE FOR: revisar documento, dados ou relatório em busca de inconsistências antes de decidir."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-14","usage:on-demand"]'
---

# [S0033] Detecção de inconsistências

Encontre conflitos internos no material fornecido sem corrigi-los com fatos externos nem
alterar o original. O método detalhado está em [procedimento](references/procedure.md).

## Contrato

1. Delimite o escopo exato: seleção, seção ou documento inteiro; nunca misture escopos.
2. Compare as afirmações entre si: contradições diretas, números incompatíveis, datas
   impossíveis, unidades, nomes e totais divergentes.
3. Para cada inconsistência, cite os dois trechos em conflito com sua localização, o
   tipo de conflito e a consequência prática.
4. Agrupe conflitos relacionados e ordene por gravidade.
5. Só sugira correção quando ela for derivável do próprio material; nunca importe um
   valor externo.
6. Preserve blocos de código, nomes próprios, links e tabelas sem alteração.

Escopo ausente ou ambíguo, material vazio ou ilegível bloqueia a análise: nomeie o
defeito e peça o recorte exato. Nenhuma inconsistência encontrada é um resultado válido,
declarado explicitamente.
