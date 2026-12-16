# Procedimento de comandos FLEXT CLI

Leia antes de mudar registro, execução ou apresentação de comandos. Confirme as
assinaturas na revisão instalada; a fachada pública é o contrato do consumidor.

## Sumário

- [Fontes e revisão](#fontes-e-revisão)
- [Escolha do binding](#escolha-do-binding)
- [Request e rota](#request-e-rota)
- [Registro e execução](#registro-e-execução)
- [Saída e falhas](#saída-e-falhas)
- [Execução e processos externos](execution.md)
- [Verificação](#verificação)

## Fontes e revisão

Versão documental: 2.2. Data: 2026-12-07.
Autor: Marlon Costa <marlon.costa@datacosmos.com.br>.

Contrato verificado em `flext-sh/flext-cli` no commit
`02162526c9844ea0ba40f7ad3afd7345c33f17e9` e na
[revisão pública `a51fd97b5e1e5f7caf1fd8da4241e6c452de1c33`](https://github.com/flext-sh/flext-cli/tree/a51fd97b5e1e5f7caf1fd8da4241e6c452de1c33/src/flext_cli/services/_cli).
Os donos de registro e descoberta, `flextcliservicecli_part_05.py` e
`flextcliservicecli_part_06.py`, são idênticos nessas revisões. O nome da branch não
substitui o commit resolvido do consumidor.

| Capacidade pública                                           | Evidência do dono na revisão fixada                                                                                                                                          |
| ------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `cli.result_route`, registro, comando único e finalização    | [operações de rotas](https://github.com/flext-sh/flext-cli/blob/02162526c9844ea0ba40f7ad3afd7345c33f17e9/src/flext_cli/services/_cli/flextcliservicecli_part_05.py)          |
| `cli.service_routes`                                         | [rotas derivadas de serviços](https://github.com/flext-sh/flext-cli/blob/02162526c9844ea0ba40f7ad3afd7345c33f17e9/src/flext_cli/services/_cli/flextcliservicecli_part_06.py) |
| `u.Cli.run_raw`, `run`, `run_checked`, `run_live`, `capture` | [processos externos](https://github.com/flext-sh/flext-cli/blob/02162526c9844ea0ba40f7ad3afd7345c33f17e9/src/flext_cli/_utilities/_runtime/commands.py)                      |
| Erro de uso e falha de domínio                               | [test_usage_error_exit_contract.py](https://github.com/flext-sh/flext-cli/blob/02162526c9844ea0ba40f7ad3afd7345c33f17e9/tests/unit/test_usage_error_exit_contract.py)        |

Os links identificam implementação e provas do dono, não paths para imports locais.
Use `cli`, `m`, `p`, `t`, `c`, `r` e `u` pela fachada pública do projeto.

## Escolha do binding

| Superfície existente                           | Capacidade a consumir                                                                                 |
| ---------------------------------------------- | ----------------------------------------------------------------------------------------------------- |
| Operações tipadas de um serviço                | `cli.service_routes(service_type, provide=...)`; composição detalhada na referência de serviços.      |
| Comandos declarados pelo consumidor            | `m.Cli.ResultCommandRoute` e `register_result_routes`.                                                |
| Binding de request, operação e receipt tipados | `cli.result_route(metadata=..., model_cls=..., handler=..., success_formatter=...)`.                  |
| Programa com um único comando                  | `cli.run_result_command(model_cls, handler, metadata, args=..., success_formatter=...)`.              |
| Serviço que também é seu input model           | Binding já existente da operação `execute`; confirme campos e dependências na referência de serviços. |

Use a capacidade que preserva o contrato já declarado. Não mantenha uma tabela manual
com nomes, modelos e handlers que `service_routes` já deriva para a mesma superfície.
Uma tabela de comandos específica, inclusive entradas de configuração de ferramentas,
continua pertencendo ao consumidor quando sua gramática não deriva dessas operações.

## Request e rota

`m.Cli.ResultCommandRoute` é congelado e rejeita campos extras. Declare `name`,
`help_text`, `model_cls` e `handler`; preserve `success_message`, `success_formatter`
e `success_type` quando usados. O tipo de mensagem padrão é
`c.Cli.MessageTypes.SUCCESS`. Mantenha os nomes públicos de comando do consumidor.

`model_cls` aceita o modelo Pydantic ou um resolver sem argumentos. O framework resolve
esse modelo quando o comando é analisado. Cada campo não excluído vira opção
keyword-only; campo obrigatório exige opção e o default vem do modelo. Um campo com
`exclude=True` precisa de default, pois o CLI não pode fornecê-lo. Campos internos
obrigatórios causam `TypeError` ao construir o comando. Um request vazio produz comando
sem opções; use o modelo vazio já existente ou `m.Cli.EmptyRequest` quando apropriado.

Mantenha input models na fachada `m` do consumidor. Validações, descrições e aliases
pertencem ao modelo. O handler recebe a instância validada e retorna `p.Result`.
Não reconstrua o modelo, converta a entrada para dict ou valide argv novamente.

`cli.result_route` mantém a identidade do request e do receipt até o formatador.
Apenas o texto formatado cruza a rota heterogênea. Uma falha passa por
`r.from_failure`; o binding não apaga sua causa, código ou dados.

## Registro e execução

A assinatura verificada de `register_result_command` recebe `route=`. Não passe
`name`, `model_cls`, `handler` ou `success_message` como keywords desse método.
Use o modelo de rota ou o construtor tipado existente. Com `request_model`, `operation`
e `format_receipt` já definidos no consumidor, o binding é:

```python
route = cli.result_route(
    metadata=m.Cli.CommandMetadata(name="archive", help_text="Arquivar trabalhos."),
    model_cls=request_model,
    handler=operation,
    success_formatter=format_receipt,
)
cli.register_result_route(app, route=route)
```

Para várias rotas, use `cli.register_result_routes(app, routes)`. Preserve a ordem e
os dados de saída do consumidor. Não adicione um segundo registro ou uma camada de
apagamento de tipos que o framework já possui.

Leia [a referência de execução](execution.md) ao criar ou executar apps, escolher
um comando único, adaptar commands externos ou chamar subprocess.

## Saída e falhas

Deixe o framework resolver sucesso: formatador explícito, depois texto ou chave
`message` do valor normalizado, depois `success_message`. Sem mensagem, não imprima.
Texto com forma de JSON é emitido sem decoração; demais mensagens usam `success_type`.
Não reproduza essa seleção ou impressão dentro do handler.

`execute_app` devolve falha ainda não apresentada, preservando erro, código, dados e
exceção. `finalize_result` apresenta uma vez em stderr: sucesso retorna 0; falha de
domínio usa `c.Cli.EXIT_CODE_FAILURE` (1); erro de uso mantém
`c.Cli.EXIT_CODE_USAGE` (2) e a mensagem nativa com a opção. Não normalize todo erro
para 1. Defeitos de chamada do framework podem levantar exceção; não os converta em
sucesso ou ausência esperada.

Verifique separadamente a política de traceback do consumidor. Nas duas revisões
consultadas, `u.Cli.commands_emit_result_error` imprime a exceção causal quando ela
existe, sem condicionar esse trecho a `cli_verbose`. Não prometa traceback apenas no
verboso sem prova. Se isso viola a política declarada do projeto, corrija o dono da
apresentação em `flext-cli`; não descarte a causa nem adicione um wrapper no handler.

## Verificação

Prove `--help`, comando válido, entrada inválida e falha de domínio pela fachada real.
Confirme saída única, código 0/1/2 apropriado, campos causais preservados e nenhum
adapter construído antecipadamente quando o binding promete resolução tardia.
Exercite subprocess quando esse é um efeito real do comando, incluindo nonzero,
timeout e sinal conforme seu contrato. Depois execute os gates Make declarados.

Se modelo, handler, porta ou API não existir na revisão instalada, peça a evidência
exata ou ajuste o dono. Não registre placeholder, handler vizinho ou adapter próprio.
