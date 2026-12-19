# Handoff final — ag-qvk2 (2026-12-17)

<!-- TOC START -->

- [Entregue e provado](#entregue-e-provado)
- [Aberto (dono e próximo passo)](#aberto-dono-e-proximo-passo)
- [Regras que valem em toda retomada](#regras-que-valem-em-toda-retomada)

<!-- TOC END -->

## Entregue e provado

- Repo `agents`: regra always-on `rules/architecture/cli-api-boundary.md` (ADR-0048
    aceito), skills donas ajustadas (`flext-cli`, `flext-service`, `flext-development`,
    `dep-injection`, `clean-architecture`), comando `flext-boundary-sweep`, catálogo
    ast-grep e gate tipado (`src/agents_governance/cli_api_boundary.py`) com fixtures.
    Prova: `make tests TESTS=tests/test_cli_api_boundary.py` → 3 passed; `make lints` e
    `make build` verdes; PR #635 mesclado em `origin/dev` (`2952e4c8`).
- Gas City: `skills/domain/gascity` e evals removidos da governança; `~/gc` fornece
  8/8 (packs `core.gc-*`, `gascity.mayor`, `gascity-docs`).
- ai-hub: harness migrado de `u.Tests.*`/`c.Tests.*` para pytest nativo por codemod
    ast-grep + ruff (pyrefly 1025 → 8), preservado em
    `refs/wip/checkpoint/sweep/ai-hub-wip-ag-qvk2-64a0d3b4` (`a477c012`), bead
    `aihub-7c5yv`.

## Aberto (dono e próximo passo)

1. **Projeção `~/.agents`**: PUBLICADA em 2026-12-17.
   `~/.agents/rules/architecture/cli-api-boundary.md` existe e a cápsula em
   `~/.agents/AGENTS.md` e `~/.config/opencode/AGENTS.md` carrega
   `architecture/cli-api-boundary` (ADR-0048). O `ai-hub deploy` saiu 1 apenas na
   superfície Claude: `~/.claude.json` teve o inode trocado por sessão ativa e os
   bytes foram preservados (bead `aihub-ltklm`), sem efeito na regra.
2. **ai-hub CA/DI**: `ai-hub wip close-bead` já não existe no runtime; `wip close` fecha
   lane, PR, workspace e bead. Restam verbos de passo públicos (`retire-worktree`,
   `retire-branch`) a decidir pelo operador.
3. **Notion SSOT** (diretriz de 17/12): um SSOT por tema na Datacosmos HQ, com origem
   de cada fato, migrando o que estiver na Home HQ. Aplicar as skills textuais
   importadas e atualizar por posições atuais. Executar em sessão com ferramentas
   Notion disponíveis.
4. **Harness ai-hub residual**: 8 achados pyrefly pré-existentes e 5 métodos complexos.

## Regras que valem em toda retomada

- Um SSOT por fato; código nunca aponta para Notion; beads pode apontar; Notion pode
  apontar para código, nunca para beads.
- `ai-hub <comando> <subcomando>` é a superfície; comando é caso de uso atômico.
- Ciclo FLEXT SOP DONE completo por fatia: uso, beads, ADRs, testes, docs, rules e
  skills juntos; migração atômica sem fallback/compatibilidade.
- Lane própria por bead; nunca editar lane alheia; lock compartilhado não se burla.
