---
name: verification-loop
description: "Verifica uma mudança na entrada real e nos gates declarados. USE FOR: comprovar funcionamento, aprovação ou conclusão. DO NOT USE FOR: explicar um conceito sem avaliar uma entrega."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","usage:router"]'
  version: 2.0.0
---

# [S0063] Loop de verificação

1. Na retomada e antes de editar, registrar ou integrar, confira a ponta incorporada,
   o código do dono e o estado atual. Memória e relatos só orientam. Uma alegação de
   ausência ("não existe") exige prova negativa na ponta atual com busca completa:
   saída truncada ou checkout atrasado não prova ausência.
2. Antes dos gates, faça a menor prova na entrada real. Registre por afirmação
   revisão, diretório, comando, saída decisiva e código de saída deste turno.
   Separe fonte, artefato instalado e serviço ativo.
   Para uma correção não trivial, prove que o teste falha com apenas a correção
   apartada em patch e passa após restaurá-la. Em projetos compilados confira a
   linha de build e recompile a cada estado. Se passar nos dois, a prova falhou.
   A prova vale na árvore publicada: saída de gerador entra inteira no commit,
   inclusive untracked; check local verde sobre untracked não reproduz no checkout
   limpo.
3. Confira os gates de `rules/workflow/canonical-commands.md` no hook e na CI.
   Diferencie teste executado, cache íntegro e execução sem prova. Um passo verde
   não corrige a saída vermelha do comando nem a recusa de um hook.
   Em monorepo, os consumidores afetados vêm do grafo (`$crg`, `impact --files`) ou da
   seleção nativa, nunca de lista à mão; rode o aceite do módulo mudado e de cada
   consumidor afetado, com o exit code como veredito. Módulo sem comando de aceite é
   lacuna, não aprovação. Todo consumidor vermelho é do agente: rastreie até a origem
   e repare no dono, sem isenção de vermelho pré-existente.
4. Preserve a primeira falha. Repare a causa e refaça a prova desde a entrada real.
   Se o erro original persiste, a falha continua. Após edição, mudança de dependência
   ou ambiente, revalide o escopo afetado. Evite repetir prova ainda válida.
5. Relate provas, falhas e pendências. Resolva bloqueios conforme
   `rules/workflow/agent-delivery-doctrine.md` e as leis 6, 8, 9 e 10 de
   `rules/law.md`. Só conclua com todo o escopo mesclado na ponta de integração
   após revisão e CI verdes, sem erros e com runtime vivo comprovado no nível acordado.
