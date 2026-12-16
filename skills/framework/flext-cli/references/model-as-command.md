# Serviços como comandos

Leia ao expor ou migrar subcomandos de serviço. O
[procedimento de rotas](procedure.md) possui os contratos de entrada, saída e execução.
Confira o lock do consumidor antes de escolher o binding.

## Operações derivadas pelo framework

Quando a superfície pública corresponde às operações do serviço, consuma
`cli.service_routes(service_type, provide=...)`. O framework usa
`u.service_operations`, deriva nomes em kebab-case e help do resumo, e seleciona o
request da operação ou `m.Cli.EmptyRequest`. Não derive nomes de modelos com strings,
não faça lookup tardio de método por nome e não mantenha uma segunda lista de operações.

Passe em `provide` a construção já pertencente à raiz de composição. O callback só
constrói o serviço quando a operação executa; `--help` não constrói seus adapters.
Ele não substitui a função catalogada por outra encontrada em runtime: o framework
invoca o callable eleito com a instância fornecida. Preserve as portas desse serviço.

Quando necessário, use `owner=` para a família herdada e `operation_prefix=` para o
prefixo público já adotado pelo consumidor. `success_formatter` recebe nome da
operação e valor. Sem esse formatador, o dono emite texto ou JSON do resultado.
Passe a tupla retornada por `service_routes` a `register_result_routes`.

Esse contrato aceita serviços que atendem a `FlextService`, inclusive hierarquias
irmãs que não herdam `FlextCliServiceBase`. Um serviço sem operações descobertas
falha; `execute()` sozinho não vira operação. Não invente métodos para contornar isso.

## Como separar entrada e implementação?

Se a CLI constrói o serviço como modelo de entrada, identifique os dados públicos
da operação e use seu request tipado. Substitua a chamada ao `execute` não ligado
pelo handler do serviço, que recebe o request validado e retorna `p.Result`.
Use `cli.result_route` para entregar o recibo tipado ao formatador sem apagar
o tipo no handler. CLI e API acessam a operação pelo contrato público.
A CLI formata o resultado e decide a saída. A API propaga o resultado e a causa.

A raiz de composição injeta os adapters nas portas do serviço conforme o contrato
de `flext-core` em `$flext-service`. A troca de adapter fica nessa raiz.
O usuário não fornece colaboradores por argv nem pelo payload da API.

## Consumidores existentes, incluindo flext-infra

Leia a fachada e as fábricas de rota do consumidor na revisão fixada. O agrupamento
check/codegen/deps/release/workspace/refactor/docs pertence ao `flext-infra`; nomes
privados de classes, arquivos e helpers não são contrato do catálogo de skills.
Não copie sua tabela, seletor de grupos, registry ou cache para outro projeto.

Preserve a gramática pública, ordem, mensagens, formatos, flags comuns e
fronteiras já usados. Se uma operação como propagação de workspace depende de
colaboradores montados pela fachada, mantenha esse caminho de composição; não ligue
uma classe isolada que perde suas portas. Quando a revisão expõe uma operação pública
como `execute_request`, `execute_payload` ou `execute_command`, confira sua assinatura
e seus efeitos antes de consumi-la; não deduza a presença pelo nome.

Factories de grupo podem carregar somente o grupo escolhido, mas isso não prova
resolução tardia por comando nem ganho de startup. Confirme `--help`, construção do
provider e importações no consumidor real antes de declarar melhora. Reutilize
`service_routes` somente onde substitui a mesma superfície com o mesmo contrato.

## Alteração e prova

1. Antes do código, registre o contrato, os consumidores e a decisão nos documentos,
   ADR, memória e Bead aplicáveis. Atualize os registros a cada etapa.
2. Na mesma fase, ligue todos os consumidores ao handler e elimine a rota antiga,
   sem fallback, placeholder ou camada de compatibilidade.
3. Prove help, sucesso, erro de uso, falha causal e efeitos pela CLI real. Confira
   resultado, causa e efeitos na API afetada. Rode os gates Make do consumidor.
4. Integre por PR, sincronize a ponta e repita a prova real no SHA integrado.
   Registre a evidência antes de iniciar outra fase.

Contrato de `service_routes` verificado no
[owner público pela fachada](https://github.com/flext-sh/flext-cli/blob/02162526c9844ea0ba40f7ad3afd7345c33f17e9/src/flext_cli/services/_cli/flextcliservicecli_part_06.py)
e em [test_service_routes.py](https://github.com/flext-sh/flext-cli/blob/02162526c9844ea0ba40f7ad3afd7345c33f17e9/tests/unit/test_service_routes.py).
Versão documental: 2.2. Data: 2026-12-16.
Autor: Marlon Costa <marlon.costa@datacosmos.com.br>.
