# ADR-0048 — Fronteira FLEXT de CLI/API: regra sempre-ativa, skills donas, varredura e gate

<!-- TOC START -->

- [Contexto](#contexto)
- [Decisão](#decisao)
- [Opções consideradas](#opcoes-consideradas)
- [Consequências](#consequencias)
- [Testes que devem existir antes do pouso (por nome)](#testes-que-devem-existir-antes-do-pouso-por-nome)

<!-- TOC END -->

**Status:** Accepted (operador, 2026-12-16); o texto da regra foi aprovado pelo operador
em 2026-12-16. **Scope:** `rules/architecture/cli-api-boundary.md`,
`config/governance.json`,
`skills/framework/{flext-cli,flext-service,flext-development}`,
`skills/project-wide/architecture/{dep-injection,clean-architecture}`,
`commands/governance/flext-boundary-sweep.md`, catálogo ast-grep e fixtures,
`docs/adr/README.md`, projeção `~/.agents`.

## Contexto

Declarações do operador em 2026-12-16: (1) tornar obrigatório o padrão FLEXT de CLI
declarativa com subcomandos roteados a handlers de serviço e composição CA/DI pelo
`flext-core`, com 100% de desacoplamento entre usuários de CLI/API e a implementação;
(2) em ambiente de agente, `git`, `bd`, `gh`, `sed`, `awk`, `find`, `grep` e muitos
outros comandos são bloqueados, então `ai-hub <comando> <subcomando>` precisa cobrir
tudo; (3) o código do ai-hub deve ser o mais CA/DI e desacoplado possível, com regras e
recursos dirigidos por configuração genérica, componentes sem customização e adaptadores
genéricos e reutilizáveis, exterminando o que estiver fora desse padrão.

Estado medido nesta lane (`wip/ag-qvk2`, base `origin/dev` `a2d721d9`):

- `flext-cli` e `flext-service` existem como skills `usage:on-demand`
    (`skills/framework/flext-cli/SKILL.md:5`,
    `skills/framework/flext-service/SKILL.md:5`); nenhuma regra always-on enforça a
    fronteira.
- O bootstrap de governança entrega oito regras (`config/governance.json:4-12`) e
    nenhuma trata de CLI/API.
- `src/agents_governance/capsule.py:82-86` falha quando uma regra de bootstrap não
    declara `capsule_summary`; `src/agents_governance/governance_config.py:172-186`
    exige que toda regra de bootstrap exista e seja always-on.
- `flext_infra` já modela o catálogo de enforcement com `EnforcementClaim` (`engine`,
    `owner`, `code`, `source`, `active`) em
    `flext_infra/_models/enforcement_catalog.py`; ast-grep é um motor declarado desse
    catálogo, não um mecanismo novo.
- `ai-hub wip` expõe o ciclo da lane (`open`, `claim`, `start`, `commit`, `sync`,
    `save`, `check`, `pr-create`, `land`, `clean`, `next`, `bead`, `evidence`) e
    `ai-hub run -- <cmd>` executa comando governado. O mesmo `wip` ainda expõe verbos de
    passo interno separados, como `close-bead` (`src/ai_hub/_constants/wip.py:295`,
    `src/ai_hub/services/wip_lifecycle.py:3838`), que o operador declarou violação séria
    de CA/DI: o bead fecha junto no caso de uso atômico `wip close` (bead, PR e
    workspace).
- `~/.agents` é projeção materializada e versionada do pacote `agents-governance`
    (ADR-0022); a fonte canônica é este repositório.

## Decisão

1. `rules/architecture/cli-api-boundary.md` passa a ser regra always-on e entra em
    `config/governance.json` `bootstrap.rules`, com o texto aprovado pelo operador.
2. As skills donas carregam o procedimento; a regra não restata procedimento:
    `flext-cli`, `flext-service`, `dep-injection` e `clean-architecture` são ajustadas;
    `flext-development` continua router, sem nova cópia; as correlatas `solid`,
    `flext-result`, `flext-config`, `settings-vs-config` e `pydantic-development` só
    mudam quando o padrão tocar o contrato delas.
3. `commands/governance/flext-boundary-sweep.md` audita a população inteira autorizada
    com ast-grep, agrupa por causa (regra, dono, consumidores), registra comando, cwd,
    exit e saída decisiva, e não fecha bead sem prova.
4. O gate ast-grep é declarado pelo catálogo nativo de enforcement do consumidor FLEXT
    (o `EnforcementCatalog` do flext-infra), com as regras empacotadas por esta
    governança. Ele falha quando um handler: resolve colaborador por nome, registro,
    container ou global; lê argv; imprime sucesso; chama `sys.exit`; importa
    `typer`/`click` fora do adapter privado; instancia adapter concreto em vez de porta;
    ou quando uma camada interna importa CLI/API; quando um componente é customizado
    fora de um adapter genérico e reutilizável; quando um valor de operador fica
    embutido em vez de vir da configuração genérica; ou quando um verbo de passo interno
    é exposto como subcomando em vez do caso de uso atômico (ex.: `close-bead`; `close`
    fecha bead, PR e workspace juntos). Ele passa em código conforme, provado por
    fixture positiva e negativa.
5. `~/gc` passa a ser o fornecedor das skills do Gas City; esta governança as consome e
    não mantém segunda cópia. Toda a árvore `skills/domain/gascity` (incluindo
    `gascity-docs` e `mayor`) e seus evals saem da governança; `gc-change`, que é skill
    de ferramenta e não do domínio da city, permanece.
6. A migração do código consumidor (ai-hub primeiro) roda em lane própria do projeto
    consumidor, com bead próprio; o ai-hub fica o mais CA/DI e desacoplado da
    implementação possível, com regras e recursos dirigidos por configuração genérica,
    componentes sem customização e adaptadores genéricos e reutilizáveis, exterminando o
    que estiver fora do padrão; esta ADR entrega a regra, a varredura e o gate que a
    provam.

## Opções consideradas

- **Só texto always-on:** rejeitada; sem gate, a violação não falha e não deixa
    evidência.
- **Gate próprio no agents-governance:** rejeitada; duplicaria o `EnforcementCatalog`
    nativo do flext-infra (lei 3 e SSOT).
- **Gate só no agents-governance:** rejeitada; não vê o código do consumidor real.
- **Duplicar as skills `gc-*` na governança:** rejeitada; duas autoridades para o
    mesmo fato.
- **Alias, fallback ou período de compatibilidade:** rejeitada; o operador exige
    migração atômica sem volta.

## Consequências

- Toda mudança de CLI/API passa a ter três provas: varredura, gate e entry point real.
- O gate vive no dono nativo do consumidor; a governança empacota as regras e a
    varredura, sem criar um segundo motor.
- A projeção `~/.agents` e a cápsula de sessão crescem com a nova regra; o orçamento
    `delivery.capsule_budget_chars` (10000) é o gate.
- As skills `gc-*` saem da governança quando a autoridade de `~/gc` for provada;
    nenhuma cópia fica para trás.
- A transferência inclui a suíte em `evals/<nome>`, mesmo quando o nome não tem o
    prefixo do domínio. Na mesma revisão, `make runtime` verifica a igualdade entre
    skills e suítes na origem e carrega o catálogo do wheel construído a partir do
    sdist.
- O inventário considera os arquivos distribuídos. Pastas vazias sem skill não
    constituem uma suíte. Arquivos órfãos, links simbólicos e suítes ausentes continuam
    inválidos.
- A projeção Waza percorre as skills do catálogo validado para selecionar as suítes.
- O catálogo interpreta o cabeçalho de cada skill uma vez por carga. Portabilidade e
    referências locais usam o mesmo conteúdo, preservando a verificação física dos
    destinos.
- O catálogo da fronteira declara as classes em listas, inclusive `applies_to: [all]`.
    A leitura rejeita um escalar com o nome da regra e do campo antes de executar o
    scanner.
- O ciclo FLEXT SOP DONE muda orientação de uso, documentação e skills juntos; nada
    pousa parcial.
- A autoridade de `~/gc` foi verificada: 8/8 skills removidas resolvem nos
    packs/skills da city. O `EnforcementCatalog` do flext-infra não é o veículo do gate
    ast-grep: os claims de ast-grep renderers são aposentados ("Retired ast-grep
    renderer claims stay inactive", `flext_infra/_utilities/enforcement_catalog.py`) e
    não há renderer implementado; o gate roda como varredura ast-grep direta pelo
    comando `flext-boundary-sweep`.

## Testes que devem existir antes do pouso (por nome)

- `tests/test_cli_api_boundary.py::test_config_declares_every_packaged_rule`
- `tests/test_cli_api_boundary.py::test_gate_accepts_conforming_fixture`
- `tests/test_cli_api_boundary.py::test_gate_rejects_every_violation_class`
- Fixtures empacotadas:
    `tests/fixtures/cli_api_boundary/{conforming,violating}/**/*.py.fixture`.
