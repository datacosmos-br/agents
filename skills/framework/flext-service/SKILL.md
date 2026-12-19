---
name: flext-service
description: "Declara e liga serviços FlextService com injeção de dependência. USE FOR: criar um serviço FLEXT, injetar dependências ou mudar seu ciclo de vida. DO NOT USE FOR: operações de Result ($flext-result), comandos CLI ($flext-cli) ou classes Python sem FLEXT."
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0038","detect:dependency:python:flext-core","detect:selected-tag:flext","effective:2026-09-18","extends:flext-development","route:project","subject:flext","usage:on-demand"]'
---

# [S0075] Composição de serviços FLEXT

Ative em um consumidor interno com `flext-core` ao declarar um serviço, compor suas
portas, configurar seu runtime ou substituir composição manual por capacidades do
kernel. O outcome é `rules/architecture/cli-api-boundary.md`. Não ative para escolher
operações de Result (`$flext-result`), registrar comandos (`$flext-cli`), alterar
classes Python sem FLEXT ou reorganizar o projeto.

Carregue os ancestrais na ordem `$solid`, `$py-dev`, `$flext-development` e depois
esta skill. Aplique `$yagni` às abstrações propostas. Este filho possui apenas a
composição de serviços; mantenha arquitetura, Result e regras gerais nos seus donos.

## Procedimento

1. Confirme a revisão instalada de `flext-core`, a fachada pública e a raiz de
   composição do consumidor. Leia [o contrato de composição](references/composition.md)
   antes de alterar portas, operações, settings ou ciclo de vida.
2. Estenda `FlextService[TResult]` (`s`) ou a base de serviço já existente no projeto.
   Implemente `execute() -> p.Result[TResult]`; o método herdado exige implementação.
   Consuma `c`, `t`, `p`, `m`, `u` e `r` pelas fachadas públicas.
3. Siga o contrato ADR-019 de Core: declare colaboradores como portas `t.Port[p.X]`,
   com protocolo verificável em runtime e `m.Field(exclude=True, description=...)`.
   Construa adapters e injete-os em `api.py`, a raiz de composição prevista nesse
   contrato. O serviço chama sua porta; não descobre o colaborador em container,
   registro ou global. A operação pública é um caso de uso completo; passos internos
   não viram operações.
4. Faça o serviço orquestrar capacidades dos donos existentes. Passe entradas já
   validadas e preserve o `p.Result`, sua causa e seus efeitos. Não replique parsing,
   subprocess, filesystem ou seleção de handlers já oferecidos pelas camadas abaixo.
5. Preserve o contrato externo ao remover composição manual. Use os accessors
   herdados somente quando o contrato de construção os admite. Serviços com portas
   obrigatórias recebem seus adapters explicitamente, inclusive em testes.
6. Prove o caminho público real: adapter correto, rejeição de porta inválida, chamada
   única, payload e falha causal. Depois execute os gates Make declarados pelo projeto.

Para contratos projetados de modelos ou serviços, resolva o ADR-018 aceito na mesma
branch e o procedimento de `$pydantic-development`. Use o gerador semântico nativo e
religue seus consumidores. Não espelhe assinaturas de SDK ou implementação à mão.

Se o protocolo da porta, o resultado, os efeitos, a precedência de settings ou o
contrato de um dispatcher existente estiverem ausentes, interrompa somente essa
alteração e peça a evidência exata. Não invente API, localizador, base ou wrapper.
