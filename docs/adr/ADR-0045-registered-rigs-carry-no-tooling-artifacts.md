# ADR-0045 — Projetos registrados como rig não carregam artefatos de beads, Gas City ou ai-hub

**Status:** Proposto (revisão do operador antes do merge), 2026-12-13.
**Scope:** `flext`, `flext-infra`, `gascity`, `beads`, `ai-hub`, `agents`, `.beads` das rigs e `city.toml`.
**Bead:** `gc-6ypns.13` (epic) / `ag-m74x` (esta lane).

## Context

Medido em 2026-12-13 na city `~/gc` (`gc 1.5.1-fc.5`, `bd 1.4.0-rc.4`, `dolt 2.7.8`):

- `gc convoy stranded` emite `native_store_unavailable gate=identity_match` para `~/flext` e
  `~/ai-hub`. Das 20 rigs, só essas duas são `LegacyMinimal` (`.beads/config.yaml` sem
  `gc.endpoint_origin|endpoint_status|dolt.host|port|socket|user`).
- O `.beads/config.yaml` dessas rigs é gerado pelo `flext-infra`
  (`templates/project/base/beads-config.yaml.j2`), que só emite o bloco `gc` com o opt-in
  `repository.gascity_enabled: true`; o `make check` remove as chaves que o `gc` escreve.
- `~/gascity/internal/beads/contract/connection.go:542-562,866` classifica `LegacyMinimal`;
  `~/gascity/cmd/gc/bd_env.go:542-556` só gera alvo de sonda para `Authoritative`;
  `cmd/gc/native_store_direct_other.go:9-11` não tem segunda via no Linux;
  `internal/beads/contract/preflight_checker.go:391-408` descarta o motivo e emite WARN genérico.
- Fatos de reuso que a decisão usa: `bd` trata `BEADS_DIR` como autoritativo e desliga a busca
  para cima (`~/beads/internal/beads/beads.go:1403-1430`); `gc` decide endpoint só por arquivo
  (`connection.go:542-552`) e usa sempre `<rig.Path>/.beads` em ~20 pontos, com
  `resolveStoreScopeRoot` (`cmd/gc/main.go:2103`) já centralizando parte; o design do gascity
  endossa env no lugar de editar arquivos (`engdocs/design/beads-dolt-contract-redesign.md:158`).
- `ai-hub` já projeta `connection.envrc` **fora** do checkout e lê `dolt-state.json`
  (`tracker_projection.py:377-402,469`), tem `DirenvLibrary` (`services/maintain.py:524-540,1238`)
  e ainda grava `.envrc.ai-hub` em cada checkout (`config/managed-artifacts.yaml:29-34`).
- `direnv` carrega `~/.config/direnv/lib/*.sh` antes de qualquer `.envrc`.
- A regra `~/agents/rules/architecture/checkout-topology.md` exige que um repo só alcance fora
  de si por configuração declarada.

## Decision

Um dono por superfície; conflito vira erro explícito:

| Superfície | Dono | Onde |
|---|---|---|
| Código e config do projeto | projeto | repositório (sem artefatos de ferramentas) |
| Store da rig (`config.yaml`, `identity.toml`, `metadata.json`) | city | `~/gc/rigs/<rig>/.beads` (declarado em `city.toml`) |
| Dados | city | servidor Dolt da city (inalterado) |
| Porta do Dolt | city | só `.gc/runtime/packs/dolt/dolt-state.json` |
| Identidade da rig no shell | ai-hub | lib `~/.config/direnv/lib/ai-hub.sh` exporta `GC_CITY_PATH`, `GC_RIG`, `BEADS_DIR` |
| Rig a partir de worktree/subprojeto | ai-hub + gc | `git rev-parse --git-common-dir` + prefixo mais longo do caminho da rig |
| Skills/hooks de provider | ai-hub/gc | diretórios do provider, nunca a rig |

Regras que decorrem da tabela:

1. Projeto registrado como rig (começando por `flext`) não contém `.beads/`, `.gascity/`,
   `.envrc.ai-hub`, `config/beads.yaml`, skills ou hooks de beads/Gas City/ai-hub.
2. A identidade chega por ambiente, entregue pelo direnv do ai-hub, transparente para
   worktrees e subprojetos; nenhum arquivo do repo é editado para isso.
3. Contradição entre arquivo e ambiente é erro explícito, nunca precedência silenciosa.
4. A porta do Dolt tem uma única autoridade viva: `dolt-state.json`.
5. Migração é por rig, uma de cada vez, com prova nos três locais (repo, worktree,
   subprojeto) antes de remover o `.beads/` do repo.

## Consequences

- `flext-infra`: removem-se `resolve_beads`, `_beads_route_gate`, `gascity_enabled`, os templates
  `beads-config.yaml.j2` / `config/beads.yaml.j2` e o bloco projetado `beads` de `tooling.yaml`.
- `gascity`: campo `store_dir` em `Rig` com padrão `<city>/rigs/<rig>/.beads` e resolvedor único;
  `ResolveScopeConfigState` aceita `GC_RIG`+`GC_CITY_PATH` como origem herdada; `gc doctor` ganha
  `rig:<name>:store-location` e reaper de worktrees; o preflight informa o motivo real.
- `ai-hub`: `DirenvLibrary` gera a lib; `.envrc.ai-hub` sai de `managed-artifacts.yaml`; o `bd()`
  do host-runtime usa o mesmo resolvedor; docs e ADR-0006/0045 emendados.
- `beads`: nenhum código novo; `BEADS_DIR` já é a porta autoritativa.
- `agents`: esta ADR; a regra `checkout-topology.md` ganha a exceção declarada do direnv.
- `gc`/city: `city.toml` declara `store_dir` por rig; docs do city atualizados; rigs migradas
  uma por vez.
- Enquanto a migração não termina, o estado atual (arquivo gerado na rig) é dívida rastreada
  pelas beads do épico `gc-6ypns.13`, não um segundo contrato.

## Alternatives considered

- **Manter `.beads` por repo (status quo):** duas autoridades para o mesmo store e um gerador
  que apaga o que o `gc` escreve; rejeitado.
- **Symlink ou store global único:** `bd` já tem a porta nativa (`BEADS_DIR`), e um symlink
  esconde a origem do dado; rejeitado.
- **`gc` editar o `config.yaml` da rig:** o design do upstream declara env como mecanismo, e
  arquivo editado por duas ferramentas volta a divergir; rejeitado.
