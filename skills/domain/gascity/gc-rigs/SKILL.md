---
name: gc-rigs
description: "Gerencia rigs do Gas City: registrar, listar, inspecionar, suspender, retomar e reiniciar. USE FOR: adicionar um projeto como rig ou operar o ciclo de vida de um rig. DO NOT USE FOR: beads de trabalho (use gc-work), mail entre sessões (use gc-mail), despacho de trabalho (use gc-dispatch)."
allowed-tools: Bash(ai-hub run -- gc *)
metadata:
  aihub.tags: '["activation:opt-in","decision:ADR-0008","detect:opt-in:gc-rigs","effective:2026-12-13","route:agent","route:project","subject:gascity","usage:on-demand"]'
---

# Rigs

**UTILITY SKILL** · INVOKES: `gc-work` (beads do rig), `gc-mail` (coordenação) · FOR
SINGLE OPERATIONS: use o verbo nativo (`ai-hub run -- gc rig list`,
`ai-hub run -- gc rig status`).

Um rig é um projeto registrado na city: cada um tem seu próprio store de beads com
prefixo único, é alvo de escopo de agentes e é onde o trabalho executa.
`ai-hub run -- gc rig --help` é a gramática; a topologia vem de `city.toml` e de
`ai-hub run -- gc rig list`, nunca de memória.

```bash
ai-hub run -- gc rig list                      # topologia real
ai-hub run -- gc rig status <name>             # estado de um rig
ai-hub run -- gc rig add <path>                # registrar
ai-hub run -- gc rig suspend <name>         # parar agentes
ai-hub run -- gc rig resume <name>          # retomar agentes
ai-hub run -- gc bd create "<title>" --rig <rig>   # bead no store do rig
```

## Ciclo do rig

- Registrar: `ai-hub run -- gc rig add <path>`; listar: `ai-hub run -- gc rig list`;
  inspecionar: `ai-hub run -- gc rig status <name>` e `gc status`.
- Suspender: `ai-hub run -- gc rig suspend <name>` (os agentes do rig param); retomar:
  `ai-hub run -- gc rig resume <name>`; reiniciar agentes:
  `ai-hub run -- gc rig restart <name>`.
- Suspensão não autoriza resume, dispatch ou mudança de topologia. O estado é lido de
  `gc status` a cada fronteira de fase e registrado na bead ativa.

## Localização

A convenção é `<city-root>/rigs/<rig-name>`. Sem caminho explícito do operador, confirme
a convenção e ofereça a alternativa antes de criar; nunca crie um rig na raiz da city
nem como irmão do diretório da city por conta própria.

## Beads do rig

Trabalho de um rig vive no store dele:
`ai-hub run -- gc bd create "<title>" --rig <rig>` e
`ai-hub run -- gc bd list --rig <rig>`; `ai-hub run -- gc bd --city <city-root>` quando
o item é central. Rode `bd context --json` antes de mutações, exija a identidade
pretendida e nunca exporte `BEADS_DIR`/`BEADS_DOLT_*` nem inicialize um store local. A
verificação de bead segue `rules/workflow/beads-traceability.md`; claim e execução
seguem a skill `gc-work`.
