# ADR-0043 — Tratamento de erros e severidade na saída da CLI e do daemon

<!-- TOC START -->

- [Authority](#authority)
- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)

<!-- TOC END -->

**Status:** Accepted (operator, 2026-12-08).
**Scope:** todo serviço e CLI de todo projeto, suas APIs, testes e projeções.
**Revision:** 1.3, 2026-12-08.
**Author:** Marlon Costa <marlon.costa@datacosmos.com.br> — Datacosmos.

## Authority

Ordem do operador em 2026-12-07, na sessão de integração do AI Hub:

> veja que erros conhecidos ou esperados (sem silenciamento), serviços e cli tem que
> tratar, e não abortar o programa se não for algo grave, coloque isso como regra
> fundamental, regras e tem que usar u.Cli.logging, WARNING - mero aviso de coisa errada
> sem impacto no funcionamento, ERROR - falha, recuperada por regras, FATAL - processo
> abortado, isso tb tem que fazer parte das regras fundamentais, o tratamento é sempre
> nos services ou cli, o propagada pela api, depende do local de uso
>
> sim, e aplique sempre
>
> veja que erros conhecidos ou esperados (sem silenciamento), serviços e cli tem que
> tratar, e não abortar o programa se não for algo grave, coloque isso como regra
> fundamental, regras e tem que usar u.Cli.logging , WARNING - mero aviso de coisa
> errada
> sem impacto no funcioannamento, ERROR - falha , recuperada por regras, FATAL -
> processo
> abortado , info - chamadas normais e informativas, debug - em toda entrada de handler,
> informacoes importantes, auto logging em comopnentes globais de apoio a diagnositico,
> trace -> debug + trace stack (se excessao em todos logging ), isso tb tem que fazer
> parte das regras fundamentais, o tratamento é sermpre nos services ou cli, o propagada
> pela api, depende do local de uso
>
> correção: regras e tem que deixar de usar u.Cli.logging e usar
> u.(trace|debug|info|warning|error|fatal)

Em 2026-12-08, o operador aprovou FATAL único para a falha final da CLI,
inclusive saída controlada não zero; para o daemon, ERROR no loop quando há
continuação declarada e FATAL apenas no encerramento por falha grave irrecuperável.

## Context

Antes desta decisão, a
[lei](https://github.com/datacosmos-br/agents/blob/dev/rules/law.md) 8 não distinguia
explicitamente
condição esperada, recuperação e aborto grave. A sessão de origem registrou, em
2026-12-07, que `ai-hub-maintain.service` terminou com `git.exc.GitCommandError` em
`git symbolic-ref --quiet HEAD`, uma condição de checkout destacado conhecida,
porque nenhuma camada a tratou.

Timeout de provedor, dependência ou arquivo opcional ausente, formato não suportado,
modelo ou tier indisponível, entrada inválida, condição de host declarada e resposta
remota prevista são exemplos de condições conhecidas. A categoria não determina
sozinha sua gravidade.

## Decision

1. A [lei 8](https://github.com/datacosmos-br/agents/blob/dev/rules/law.md) concentra o
   contrato normativo. Serviço ou CLI
   decide tratamento e severidade no local de uso. A API propaga a falha pelo seu
   contrato, preservando o Result ou a exceção original; não inventa recuperação.
2. O tratamento preserva causa e resultado. Recuperação declarada permite continuar
   o trabalho independente saudável; falha da operação conserva o bloqueio dos seus
   dependentes e aparece no resumo.
3. A fronteira que decide emite uma vez por `u.trace`, `u.debug`, `u.info`,
   `u.warning`, `u.error` ou `u.fatal`, conforme a lei 8. O dono do processo
   decide o encerramento.
4. Gravidade depende da possibilidade de continuar com segurança. Corrupção ou
   perda de dados, invariante violada e estado inseguro exigem essa avaliação;
   desconhecer a classificação não torna a falha grave por si só.
5. Propagação conserva causa, código, dados, exceção e traceback. Logging não
   substitui o resultado necessário ao chamador. Um fallback que apaga a causa,
   `except` vazio ou equivalente não é tratamento.
6. O aceite pelo ponto de entrada público prova continuidade no caso tratado não
   grave, aborto no caso grave e causa/severidade observáveis. Resultado final
   falho da CLI conserva saída não zero; propagação pela API conserva o chamador.

## Consequences

A [lei 8](https://github.com/datacosmos-br/agents/blob/dev/rules/law.md) é o único owner
normativo. Seus requisitos substituem
os arquivos concorrentes `expected-errors.md` e `expected-error-handling.md`, sem
uma rota de compatibilidade. Serviços e CLIs que abortam numa condição esperada
não grave, engolem a causa ou inventam um segundo logger são corrigidos no dono.

A superfície `u.trace|debug|info|warning|error|fatal` pertence à ferramenta
nativa: se `u.info`, `u.error` ou `u.fatal` ainda não existirem no pin, a
capacidade é adicionada no upstream, nunca reimplementada no projeto consumidor. A
regra é sempre ativa e vale para toda sessão, projeto e worktree.
