# Execução de apps e processos FLEXT CLI

Leia ao criar ou executar apps, expor commands externos ou chamar binários.
Confirme o contrato da revisão instalada conforme as
[fontes do procedimento](procedure.md#fontes-e-revisão).

## Apps e fronteiras

Crie o app com `create_app_with_common_params` quando o consumidor utiliza as flags
globais compartilhadas. Essa callback configura o runtime injetado do framework.
Execute com `cli.execute_app(app, prog_name=..., args=...)` e entregue o Result a
`cli.finalize_result` na fronteira externa. Essa finalização devolve o exit code.

Para um único comando, `run_result_command` já cria, registra, executa e finaliza o
app. As opções seguem o nome do programa, sem token de subcomando. `args=None` usa
`sys.argv[1:]`; help explícito prevalece sobre a docstring do modelo; sem
`success_formatter` não há saída de sucesso. Não construa outro app para repetir isso.

| Necessidade | Fronteira pública |
| --- | --- |
| App próprio | `cli.execute_app` → `u.Cli.framework_execute` |
| Command Click externo | `cli.execute_external_command` → `u.Cli.framework_execute_external` |
| Expor app como command externo | `cli.external_command` → `u.Cli.framework_external_command` |
| Dirigir a CLI real em verificação | `cli.invoke_app` → `u.Cli.framework_invoke`, com `NO_COLOR` controlado pelo dono |
| Binário externo | `u.Cli.run*`, com argv como dados |

## Processos externos

Selecione a API pelo dado que a operação precisa preservar:

| API | Resultado relevante |
| --- | --- |
| `u.Cli.run_raw` | `CommandOutput` com stdout, stderr e `ProcessOutcome`, inclusive exit não zero quando o ciclo termina sem falha de infraestrutura. |
| `u.Cli.run` | Exige exit zero, sem timeout nem sinal encaminhado; falha mantém os campos de outcome em `error_data`. |
| `u.Cli.run_checked` | Mesma exigência, sucesso como `bool`. |
| `u.Cli.run_live` | Streams herdados; não fornece uma captura completa para inspeção posterior. |
| `u.Cli.capture` | stdout com `strip()`; inadequado para preservar bytes ou espaços exatos. |

`run` usa stderr ou stdout como detalhe textual da falha; não mantém os dois streams
inteiros nessa falha. Use `run_raw` quando o chamador precisa publicá-los integralmente.
`run_bytes` mantém bytes quando decodificação é parte do contrato. Uma falha do runtime
pode ocorrer após iniciar o processo; não trate `Result.failure` como prova de ausência
de efeitos. Não faça retry automático.

Use `m.Cli.ProcessOptions` para ambiente, stdin, deadline e sinalização conforme o
contrato instalado. `env` normalmente sobrepõe o ambiente herdado; declare
`inherit_environment=False` quando o contrato exige substituição integral. `timeout`
e deadline absoluto são mutuamente exclusivos. O supervisor possui a árvore de
processos, encaminhamento de sinais e cleanup; não replique kill/wait no consumidor.

Para workers concorrentes, use a `process_signal_wave` da thread principal e passe-a
nas opções, ou `run_in_signal_wave`, quando o contrato exigir esse supervisor.
Preserve as políticas próprias do consumidor, como reprovar warnings ou saída vazia;
essas políticas não são garantidas automaticamente por `run`.

Versão documental: 1.0. Data: 2026-12-07.
Autor: Marlon Costa <marlon.costa@datacosmos.com.br>.
