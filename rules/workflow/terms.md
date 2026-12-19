---
description: Termos compartilhados da lei, cada um válido só no ambiente que o declara
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-12-18","route:both"]'
---

# [R0035] Termos

Cada termo vale no ambiente que o declara; um sistema ausente segue a regra do seu dono,
nunca é presumido e nunca recebe substituto.

- **operador**: a pessoa principal; suas palavras valem ao vivo ou registradas no tracker.
- **dono**: quem decide o fato - classe, regra, ferramenta, projeto ou operador.
- **tracker**: o registro de trabalho selecionado pelo projeto ou operador (Beads
  quando selecionado; Jira para demanda); sem seleção, nenhuma bead é exigida
  ([rastreabilidade de Beads](beads-traceability.md)).
- **bead**: um item de trabalho no tracker. **fatia**: um passo de trabalho completo, com
  sua evidência e seu PR.
- **ponta**: a branch de integração declarada do repositório; **ponta de integração**
  é o seu commit mais novo.
- **lane**: uma bead (ou, sem tracker, o assunto da sessão, conforme
  [beads-traceability](beads-traceability.md)) + sua branch + sua worktree + sua sessão;
  **worktree** é um checkout Git próprio.
- **ator**: uma sessão, agente ou pessoa agindo; **árvore compartilhada** é o checkout
  usado por mais de um.
- **runtime**: o artefato instalado que serve o ponto de entrada real; **release
  instalado** é esse artefato, não o checkout editável.
- **gate**: a verificação declarada que bloqueia o avanço; **hook** é o gatilho que a
  executa. **base vermelha**: a revisão onde o gate declarado falha.
- **cutover**: a troca atômica do alvo antigo pelo novo, com os consumidores religados.
- **pares**: textos do mesmo dono e nível; vale o aprovado mais novo.
- **fix-forward**: corrigir para frente, sobre a mudança existente, sem reverter.
- **review**: a revisão independente de outro agente; **CI**: a verificação contínua
  declarada do PR.
- **lock**: o lock de admissão ou execução de um dono; dessincronizado, bloqueia só o
  que ele protege.
- **concessão exclusiva**: o ato que só o operador pode fazer.
- **harness**: o arranjo de teste; falsificado quando substitui o comportamento real
  por um simulacro.
- **operação longa**: a que excede o prazo declarado pelo projeto nos
  [comandos canônicos](canonical-commands.md).
- **incidente**: falha em runtime vivo que exige restauração; não se mantém nem se cria.
- **código R/S/C/A**: identificador único de regra, skill, comando ou ADR, resolvido no
  índice global.
- **sistema externo**: AI Hub, Beads, Gas City, OpenViking, Notion, Jira, Confluence,
  GMUD, forge, Make; vale só onde existe e está selecionado.
- **upstream**: o projeto de origem de um fork.
- **termo FLEXT**: `u.*`, dispatcher, daemon, supervisor, facade, MRO; vale só onde o
  projeto declara FLEXT, com o detalhe no [python](../python.md) e na skill `flext-law`.
