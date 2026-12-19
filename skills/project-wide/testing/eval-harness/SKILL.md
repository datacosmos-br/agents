---
name: eval-harness
description: "Desenha avaliações repetíveis com resultados observáveis. USE FOR: medir comportamento de agentes, prompts ou fluxos e detectar regressões. DO NOT USE FOR: explicar uma asserção ou só executar testes existentes."
allowed-tools: Read, Write, Edit, Bash, Grep, Glob
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
---

# [S0107] Avaliação de comportamento

Antes de escrever, identifique o comportamento observável, entradas, referência de
comparação, artefato esperado, limite de falha, critério de sucesso, responsável e
destino do relatório. Se faltar um critério decisivo, indique a lacuna sem criar
artefatos nem presumir resultados.

## Cenários e comparação

- Capacidade nova. Exercite uma entrada do domínio e confira o resultado material.
- Regressão. Compare a mesma entrada e o comportamento que deve permanecer estável.
- Falha. Remova uma entrada indispensável e verifique a primeira causa e a ausência
  de efeitos.
- Não ativação. Escolha um pedido próximo com resposta útil própria. Verifique essa
  resposta e a ausência de ações da skill ou de substitutos.

No catálogo de skills, siga os três papéis de `$skill-governance`. Inclua a prova de
regressão no cenário aplicável. Preserve a estrutura de testes do projeto.

Use um avaliador determinístico para todo critério que puder codificar, incluindo
saídas, códigos de retorno e artefatos. Reserve o julgamento humano ou de modelo
para critérios semânticos explícitos que não puder codificar.
Separe a rubrica por cenário. Um avaliador que exige o produto final na recusa
reprova a resposta correta. Experimente uma resposta incompleta para descobrir se
o avaliador aprova a mera repetição dos termos do pedido.

## Execução

Use a entrada de avaliação do projeto com entradas, versão e avaliador identificados.
Preserve saída não zero, timeout, sinal, exceção e causa. Não repita tentativa
obrigatória falha nem troque modelo ou avaliador. `pass@k` mede ao menos um acerto
em k tentativas. `pass^k` exige todos os acertos. A métrica agregada não apaga falhas.

Separe plano, validação estrutural e execução observada. Só publique o relatório
completo com comando, estado de saída, resultado decisivo, artefatos e veredito de
cada cenário. Remova temporários e relatórios substituídos pelo fluxo autorizado
do projeto, sem deixar resíduos.
