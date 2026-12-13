---
name: prompt-enhancer
description: "Transforma um pedido vago em contrato executável: objetivo, escopo, aceite e skills. USE FOR: pedido for vago, amplo, misturar objetivos ou não disser como provar o resultado."
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-07","usage:on-demand"]'
---

# Prompt enhancer

Transforma o pedido do operador em contrato executável antes do primeiro efeito. Ative
quando o pedido é vago, amplo, mistura objetivos ou não diz como provar o resultado. Não
ative para pedido cuja mudança ou comando e resultado esperado já estejam definidos.
Nomear um arquivo ou comando, sozinho, não torna um pedido vago específico.

## Procedimento

1. Leia o pedido literal e o contexto já carregado (regras, Bead, plano, repositórios).
   Nunca invente fato ausente.
2. Escreva o contrato em quatro linhas:
   - **Objetivo:** o resultado observável, em uma frase.
   - **Escopo:** repositórios, donos e superfícies tocados; o que fica fora.
   - **Aceite:** o comando ou comportamento em runtime que prova o resultado.
   - **Skills:** a cadeia de processo da rule `workflow/skill-routing`.
   - **Gates:** uma linha `G<n> <resultado> — CHECK: <comando> — EXPECT: <token>` por
     resultado exigido; resultado que nenhum comando decide é gate manual do revisor.
   - **Corte:** mais de três entregas ou mais de um commit vira fatias independentes,
     cada uma com seus gates; fatias sem dependência rodam em paralelo.
3. Se uma lacuna muda o que será feito, faça uma pergunta direcionada com a resposta
   recomendada primeiro. Se não muda, assuma o padrão seguro e declare a suposição.
4. Execute contra o contrato; ao fechar, reporte em `caveman` cada linha de aceite com
   evidência.

## Limites

Refina forma e escopo; nunca amplia autorização, troca a intenção do operador ou
suaviza a lei. O texto original do operador continua sendo a autoridade.
