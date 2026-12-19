---
name: planejamento-orcamentario-revisao
description: 'Revisa números de um planejamento orçamentário contra fontes reais e valida a planilha no LibreOffice. USE FOR: pente-fino de valores Oracle/OCI/OPN, conciliação de cartão x notas, conferência de histórico contábil e validação UNO de uma versão do planejamento Datacosmos. DO NOT USE FOR: criar orçamento novo sem fonte.'
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-12-15","usage:on-demand"]'
---

# [S0041] Revisão do planejamento orçamentário

Lições do ciclo Datacosmos 2027 (v3.2 → v4.6), todas comprovadas em documentos.

## Regras que evitam erro

1. **Linha + ajuste, mês a mês.** Conferir a soma mensal de cada linha e do seu ajuste,
   nunca só o total anual. Um ajuste pode achatá-la e esconder a rampa aprovada (caso
   OCI 2027: rampa 18/13/8 mil aprovada virava R$ 12 mil fixos porque o ajuste somava
   exatamente o inverso).
2. **Oracle não é natureza de cartão.** Separar competência (nota do fornecedor) de
   caixa (cartão, boleto, acordo). Manter Oracle fora da chave de rateio dos cartões; o
   histórico de cartão aparece só na conciliação.
3. **Dado não confirmado é ND com dono, valor e motivo**, nunca zero. Zero que esconde
   pendência é gambiarra; a linha visível "não somada" é o tratamento real.
4. **Antes de somar contas contábeis**, usar só as folhas (ou o topo com o sinal
   conferido): conta de grupo + analítica soma duas vezes.
5. **Cada valor precisa de documento**: NF-e (PDF/XML), fatura, Nibo, contrato. Se não
   existe, é ND.
6. **Dívida não é despesa de competência**: entra só no caixa.
7. **Provisão não é cotação**: rotular provisão e manter a parcela do próximo ciclo
   condicional até o boleto real.

## Verificação mínima antes de publicar

- LibreOffice UNO com recálculo real: zero erros de fórmula na área usada.
- Matriz de cenários vinculada (Resumo x Dados) igual aos valores esperados.
- Painel: anual = soma dos 12 meses; resíduo da ponte = 0.
- Sensibilidades: mudam o resultado e restauram exatamente.
- Histórico: `Total/ano` = soma dos meses; cada exercício fecha contra o total publicado
  (folhas para o plano antigo, topo com sinal para o novo).
- Reabrir o arquivo salvo e conferir os controles (Não/PJ).

## Cuidados de ferramenta

- `openpyxl` pode gerar XLSX que o UNO recusa abrir; converter antes com
  `soffice --headless --convert-to xlsx`.
- Remover locks `.~lock*` antes do LibreOffice; uma instância por vez (porta UNO).
- `rclone copyto` por cima do mesmo nome preserva o ID do Drive; comparar hashes local x
  Drive depois de publicar.
- Ao medir duplicação, excluir o histórico arquivado e rodar jscpd como gate.

## Evidência de origem

- v4.6 validada no LibreOffice 26.8.3.1 com `FALHAS: []`, 0 erros, matriz vinculada,
  Painel v12 anual = mensal, sensibilidades restauradas e reabertura Não/PJ.
- v3.5 validada no mesmo núcleo (0 erros, matriz, controles restaurados), sem bloco de
  painel, porque a linhagem 3.x não tem esse bloco.
- Histórico 2020–2025: 175 linhas, 6 exercícios fechados contra os totais publicados, 0
  grupos incoerentes.
