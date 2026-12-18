---
name: flext-cli
description: "Cria e muda comandos CLI FLEXT declarativos com handlers que retornam resultado. USE FOR: adicionar ou alterar comandos, rotas, formatters ou saída da CLI em projeto FLEXT. DO NOT USE FOR: composição de Result, portas de serviço, propriedade de configuração ou scripts sem essa dependência."
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0038","detect:dependency:python:flext-cli","detect:selected-tag:flext","effective:2026-09-17","extends:flext-development","route:project","subject:flext","subject:python","usage:on-demand"]'
---

# [S0069] Comandos e rotas FLEXT CLI

Ative em um consumidor interno com `flext-cli` ao adicionar ou mudar comandos,
requests tipados, rotas, formatadores, códigos de saída ou execução do framework.
Não ative para composição de Result (`$flext-result`), portas de serviço
(`$flext-service`), propriedade de configuração ou scripts sem essa dependência.

Carregue `$solid`, `$py-dev` e `$flext-development` antes desta skill. Confirme o lock
e a fachada pública do consumidor. Leia [o procedimento](references/procedure.md)
para escolher o binding nativo. O outcome é `rules/architecture/cli-api-boundary.md`. Leia [a referência de serviços como comandos](references/model-as-command.md)
ao expor um subcomando ou migrar um serviço usado como entrada da CLI.
Leia [execução e processos](references/execution.md) ao criar apps, escolher a
fronteira de execução ou invocar binários externos.

## Procedimento

1. Identifique o request e a operação já existentes. Use `service_routes` quando a
   superfície deriva das operações públicas do serviço; use `ResultCommandRoute`
   quando o projeto declara comandos próprios; use `run_result_command` para um
   comando único. Aplique somente APIs presentes na revisão instalada. Um subcomando é
   um caso de uso completo do usuário, nunca um passo interno: o verbo atômico
   (`close`) faz tudo que o caso de uso exige; verbos de passo (`close-bead`) não existem.
2. Deixe a fachada validar argv uma vez. Cada subcomando chama o handler de
   serviço que recebe o request e retorna `p.Result`. A gramática própria e o
   comando único mudam o registro da rota, sem deslocar a operação para a CLI.
   Siga `$flext-service` para injetar as dependências na raiz de composição.
   Quem usa CLI ou API fornece dados, sem montar implementações.
3. Reutilize `result_route` para ligar request, operação e formatador tipados quando
   esse binding já atende ao contrato. Registre rotas pela fachada e preserve ordem,
   aliases, mensagem, tipo de saída e lazy loading definidos pelo consumidor.
4. Execute o app com `execute_app`, que delega a `u.Cli.framework_execute`, e finalize
   na fronteira externa. Preserve falha de domínio, erro de uso, causa e código;
   mantenha apresentação e saída com seus donos.
5. Use `u.Cli.run*` somente para executáveis externos. Preserve saída, ambiente,
   timeout e sinais exigidos pela operação. Não execute o próprio app por subprocess.
6. Prove help, entrada inválida, sucesso e falha pela CLI real e confira os efeitos
   pela API afetada antes dos gates Make.

Mantenha `typer` e `click` no adapter privado do framework. Não analise argv, imprima
sucesso ou chame `sys.exit` dentro de rotas e handlers. Se faltar modelo, handler,
porta ou assinatura, peça o contrato ausente; não invente comando ou wrapper.
