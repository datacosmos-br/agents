# Contrato de composição FLEXT

Leia ao mudar portas, descoberta de operações, settings ou ciclo de vida de um serviço.

## Sumário

- [Fontes e revisão](#fontes-e-revisão)
- [Portas e raiz de composição](#portas-e-raiz-de-composição)
- [Orquestração e resultados](#orquestração-e-resultados)
- [Operações e transporte](#operações-e-transporte)
- [Settings e ciclo de vida](#settings-e-ciclo-de-vida)
- [Prova e limites](#prova-e-limites)

## Fontes e revisão

Versão documental: 1.1. Data: 2026-12-07.
Autor: Marlon Costa <marlon.costa@datacosmos.com.br>.

Confira o lock e as fontes da revisão usada pelo consumidor antes de aplicar a receita.
As APIs abaixo foram verificadas em `flext-sh/flext-core` no commit
`f5aea7fe4ac8bf59120998a15511c10c806b7027` e na
[revisão pública `db85f9a209ec9d0306016e8b1403382d58ef579e`](https://github.com/flext-sh/flext-core/blob/db85f9a209ec9d0306016e8b1403382d58ef579e/src/flext_core/service.py).
O contrato relevante é igual nessas revisões.

| Capacidade pública                           | Dono verificado                                                                                                                                        |
| -------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `FlextService` / `s`, portas e accessors     | [service.py](https://github.com/flext-sh/flext-core/blob/f5aea7fe4ac8bf59120998a15511c10c806b7027/src/flext_core/service.py)                           |
| `u.service_operations`, `m.ServiceOperation` | [discovery.py](https://github.com/flext-sh/flext-core/blob/f5aea7fe4ac8bf59120998a15511c10c806b7027/src/flext_core/_utilities/discovery.py)            |
| Injeção e rejeição de portas                 | [test_service_bootstrap.py](https://github.com/flext-sh/flext-core/blob/f5aea7fe4ac8bf59120998a15511c10c806b7027/tests/unit/test_service_bootstrap.py) |

Os links identificam evidências do dono. Importe apenas a fachada pública instalada.
Não transforme paths internos ou nomes de fixtures em contratos de consumidor.

## Portas e raiz de composição

Estenda a base existente do projeto quando ela já combina `s` e suas utilidades.
Declare o tipo de resultado na base e implemente `execute() -> p.Result[TResult]`.
Mantenha cada classe no domínio que possui; não crie uma base para uniformizar nomes.

Declare uma dependência conforme o ADR-019 documentado pelo kernel:
`colaborador: t.Port[p.X] = m.Field(exclude=True, description=...)`.
Use o protocolo real de `p` do consumidor, marcado com `@runtime_checkable`.
Não invente `p.X` se o contrato ainda não existe. Esse contrato define `api.py` como
raiz de composição: ela constrói o adapter e passa a instância pelo campo. A porta
não entra no JSON Schema.

O kernel valida a conformidade da porta na construção e na atribuição. Protocolos
sem verificação em runtime são rejeitados. Aliases, origens genéricas e classes
concretas são aceitos pelo contrato de `t.Port`; seus argumentos genéricos não são
validados recursivamente. Não confunda essa validação estrutural com prova dos efeitos.

Mantenha a interface que o consumidor já usa, como `self.store.archive()`, e injete
seu dono. Não obtenha o store por `fetch_global`, `container.resolve`, registro ou
atributo criado implicitamente. Uma fachada de serviços pode ser uma porta quando
seu protocolo já é o contrato aprovado; não a use como localizador genérico.

## Orquestração e resultados

Use `m` para comandos e dados de entrada, `p`/`t` para contratos externos e `r` para
construir resultados. Valide entrada externa uma vez na fronteira e passe o modelo
validado até a operação. Faça o serviço chamar capacidades por suas portas; deixe
implementação de processo, formato, I/O e configuração com seus donos.

Preserve a transformação que pertence ao serviço. Por exemplo, se o store retorna
`p.Result[int]` e o serviço promete `p.Result[bool]`, `map(lambda count: count > 0)`
transforma somente o sucesso e propaga a falha. Não troque a falha por dict, `False`,
valor padrão ou um novo erro que descarte `error_code`, `error_data` e `exception`.
Delegue escolhas detalhadas de composição à skill `$flext-result`.

Conserve efeitos dentro de `execute()` ou das operações existentes. Em um consumidor
com dispatcher, mantenha seu contrato e seu dono de composição; injete a porta
necessária. Registro de handlers pertence à composição já declarada, nunca à busca
de colaboradores dentro do serviço. Não copie o kernel, o dispatcher ou suas tabelas.

## Operações e transporte

Quando o consumidor precisa descobrir operações, use `u.service_operations` da revisão
instalada. O dono retorna `m.ServiceOperation` com nome, resumo, request, output e
callable; não replique reflexão, convenções de nome ou um catálogo paralelo.

No contrato verificado, operações são métodos públicos de instância abaixo de
`FlextService`, sem entrada ou com um request protocol, retornando `p.Result`.
`h.handler` associa o request model concreto quando necessário. `execute()` pertence
ao kernel e não é uma operação descoberta. Métodos estáticos, classmethods,
properties, validadores e serializers também ficam fora desse catálogo.

Use `owner=` apenas para selecionar uma família herdada que já pertence à MRO.
Formato inválido, colisão entre classes irmãs, ausência de operações ou owner externo
falham com `TypeError`; não filtre o erro para produzir uma lista vazia. Para uma CLI
que expõe essas operações, delegue à skill `$flext-cli` e ao `service_routes` nativo
quando disponível. Um serviço que só possui `execute` exige o binding já apropriado
a esse comando, não uma operação artificial criada para satisfazer a descoberta.

## Settings e ciclo de vida

Preserve a política de runtime da base do projeto. Os campos herdados
`runtime_settings`, `settings_type` e `settings_overrides` permitem as entradas que o
kernel resolve; não implemente precedência ou clonagem paralelas. Use o contrato
aceito do consumidor para decidir quais delas fornecer.

| Necessidade                                                   | Uso do contrato existente                                                |
| ------------------------------------------------------------- | ------------------------------------------------------------------------ |
| Serviço com portas ou dados obrigatórios                      | Construa-o com todos os argumentos na raiz de composição.                |
| Settings isolados com portas obrigatórias                     | Passe a cópia de settings e os adapters na mesma construção explícita.   |
| Serviço construível sem outros argumentos                     | `with_settings(settings)` cria `cls(runtime_settings=settings.clone())`. |
| Instância compartilhada de serviço construível sem argumentos | `fetch_global()` retorna o singleton da classe sob lock.                 |
| Isolamento de testes desse singleton                          | `reset_for_testing()` descarta a instância da classe.                    |

`fetch_global()` e `with_settings()` não suprem portas obrigatórias. A construção
incompleta levanta `ValidationError`. Não adicione defaults ou consultas globais para
contornar isso. `__init_subclass__` mantém a instância por classe; herde os accessors.
A regra ENFORCE-057 rejeita a redeclaração local do kernel de singleton.

Mantenha uma fachada compartilhada de módulo somente quando o projeto já possui esse
ponto de entrada e sua construção é válida. Isso não autoriza estado global adicional
nem acesso a colaboradores por singleton dentro dos serviços.

## Prova e limites

Exercite a interface pública com o adapter real: uma chamada por operação, resultado
positivo, resultado vazio esperado e falha preservando causa, código e dados.
Confirme rejeição de porta inválida e mantenha o schema livre de colaboradores.
Só prove singleton/reset nos serviços cuja construção sem argumentos é válida.

Se a versão instalada não expõe uma capacidade mencionada, use o contrato verificado
que o projeto já possui ou proponha a mudança no dono. Não implemente shim, registro
paralelo, stub ou compatibilidade no consumidor. Termine com os gates Make nativos.
