# ADR-0045 — Projetos registrados como rig não carregam artefatos de beads, Gas City ou ai-hub

<!-- TOC START -->

- [Contexto](#contexto)
- [Decisão](#decisao)
- [Consequências](#consequencias)
- [Alternativas consideradas](#alternativas-consideradas)

<!-- TOC END -->

**Status:** Accepted, 2026-12-13. **Escopo:** todas as rigs, a cidade e os serviços de
integração. Complementa ADR-0008 e ADR-0036. **Beads:** `gc-6ypns.13`, `ag-m74x` e
`ag-se56`.

## Contexto

Em 13/12/2026, o diagnóstico inicial de `flext` e `aihub` registrou falhas de
`identity_match`. O gerador do projeto podia remover de `.beads/config.yaml`
as chaves de endpoint escritas pela cidade. O preflight classificava o arquivo
como `LegacyMinimal` antes de consultar o banco. A ausência de aviso em uma
execução posterior não prova que o store migrou.

O Beads já respeita `BEADS_DIR`. O AI Hub já lê `dolt-state.json` e projeta
conexões fora do checkout. A identidade por ambiente segue o desenho de
`engdocs/design/beads-dolt-contract-redesign.md` do Gas City.

## Decisão

| Superfície                                                     | Dono        | Onde                                                                               |
| -------------------------------------------------------------- | ----------- | ---------------------------------------------------------------------------------- |
| Código e config do projeto                                     | projeto     | repositório (sem artefatos de ferramentas)                                         |
| Store da rig (`config.yaml`, `identity.toml`, `metadata.json`) | city        | `~/gc/rigs/<rig>/.beads` (declarado em `city.toml`)                                |
| Dados                                                          | city        | servidor Dolt da city (inalterado)                                                 |
| Porta do Dolt                                                  | city        | só `.gc/runtime/packs/dolt/dolt-state.json`                                        |
| Identidade da rig no shell                                     | ai-hub      | lib `~/.config/direnv/lib/ai-hub.sh` exporta `GC_CITY_PATH`, `GC_RIG`, `BEADS_DIR` |
| Rig a partir de worktree/subprojeto                            | ai-hub + gc | `git rev-parse --git-common-dir` + prefixo mais longo do caminho da rig            |
| Skills/hooks de provider                                       | ai-hub/gc   | diretórios do provider, nunca a rig                                                |

Regras que decorrem da tabela:

1. Projeto registrado como rig (começando por `flext`) não contém `.beads/`,
    `.gascity/`, `.envrc.ai-hub`, `config/beads.yaml`, skills ou hooks de beads/Gas
    City/ai-hub.
2. A identidade chega por ambiente, entregue pelo direnv do ai-hub, transparente para
   worktrees e subprojetos; nenhum arquivo do repo é editado para isso.
3. Contradição entre arquivo e ambiente é erro explícito, nunca precedência silenciosa.
4. A porta do Dolt tem uma única autoridade viva: `dolt-state.json`.
5. Migrar primeiro `flext`, depois `aihub` e então as demais rigs, uma por vez, com
    prova nos três locais (repo, worktree, subprojeto) antes de remover o `.beads/` do
    repo.

## Consequências

- `flext-infra`: removem-se `resolve_beads`, `_beads_route_gate`, `gascity_enabled`,
    os templates `beads-config.yaml.j2` / `config/beads.yaml.j2` e o bloco projetado
    `beads` de `tooling.yaml`.
- `gascity`: campo `store_dir` em `Rig` resolvido por `EffectiveStoreDir`. Sem
    declaração, a rig mantém `<rig.Path>/.beads`. Na migração, a cidade declara o
    caminho da tabela. `ResolveScopeConfigState` aceita `GC_RIG`+`GC_CITY_PATH` como
    origem herdada; `gc doctor` ganha `rig:<name>:store-location` e reaper de worktrees;
    o preflight informa o motivo real.
- `ai-hub`: `DirenvLibrary` gera a lib; `.envrc.ai-hub` sai de
    `managed-artifacts.yaml`; o `bd()` do host-runtime usa o mesmo resolvedor; docs e
    ADR-0006/0045 emendados.
- `beads`: nenhum código novo; `BEADS_DIR` já é a porta autoritativa.
- `agents`: esta ADR; a regra `checkout-topology.md` ganha a exceção declarada do
    direnv.
- `gc`/city: `city.toml` declara `store_dir` por rig; docs do city atualizados; rigs
    migradas uma por vez.
- Enquanto a migração não termina, o estado atual (arquivo gerado na rig) é dívida
    rastreada pelas beads do épico `gc-6ypns.13`, não um segundo contrato.

## Alternativas consideradas

- **Manter `.beads` por repo (status quo):** duas autoridades para o mesmo store e um
    gerador que apaga o que o `gc` escreve; rejeitado.
- **Symlink ou store global único:** `bd` já tem a porta nativa (`BEADS_DIR`), e um
    symlink esconde a origem do dado; rejeitado.
- **`gc` editar o `config.yaml` da rig:** o design do upstream declara env como
    mecanismo, e arquivo editado por duas ferramentas volta a divergir; rejeitado.
