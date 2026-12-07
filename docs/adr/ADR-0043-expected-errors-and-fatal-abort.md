# ADR-0043 — Erros conhecidos são tratados; só a falha grave aborta

**Status:** Accepted (operator, 2026-12-07).
**Scope:** todo serviço e CLI de todo projeto, suas APIs, testes e projeções.

## Authority

Ordem do operador em 2026-12-07, na sessão de integração do AI Hub:

> veja que erros conhecidos ou esperados (sem silenciamento), serviços e cli tem que
> tratar, e não abortar o programa se não for algo grave, coloque isso como regra
> fundamental, regras e tem que usar u.Cli.logging, WARNING - mero aviso de coisa errada
> sem impacto no funcionamento, ERROR - falha, recuperada por regras, FATAL - processo
> abortado, isso tb tem que fazer parte das regras fundamentais, o tratamento é sempre
> nos services ou cli, o propagada pela api, depende do local de uso

> sim, e aplique sempre

> veja que erros conhecidos ou esperados (sem silenciamento), serviços e cli tem que
> tratar, e não abortar o programa se não for algo grave, coloque isso como regra
> fundamental, regras e tem que usar u.Cli.logging , WARNING - mero aviso de coisa errada
> sem impacto no funcioannamento, ERROR - falha , recuperada por regras, FATAL - processo
> abortado , info - chamadas normais e informativas, debug - em toda entrada de handler,
> informacoes importantes, auto logging em comopnentes globais de apoio a diagnositico,
> trace -> debug + trace stack (se excessao em todos logging ), isso tb tem que fazer
> parte das regras fundamentais, o tratamento é sermpre nos services ou cli, o propagada
> pela api, depende do local de uso

> correção: regras e tem que deixar de usar u.Cli.logging e usar
> u.(trace|debug|info|warning|error|fatal)

## Context

A [lei](../../rules/law.md) 8 manda tratar o erro e deixar a falha real abortar; faltava o
limite explícito entre a condição esperada e a falha grave, e um vocabulário único de
severidade. Medido em 2026-12-07: `ai-hub-maintain.service` terminou com
`git.exc.GitCommandError` em `git symbolic-ref --quiet HEAD`, uma condição de checkout
destacado conhecida, porque nenhuma camada a tratou.

## Decision

1. O tratamento pertence ao dono: o serviço ou a CLI classifica a condição e decide o
   resultado. A API apenas propaga o resultado tipado ao chamador; não captura, não
   escolhe severidade e não decide o que fazer — isso depende do local de uso.
2. Condição conhecida ou esperada é tratada sem abortar o programa: o dono emite a
   severidade declarada, mantém o processo vivo e limita a degradação ao que a condição
   afeta.
3. A emissão usa `u.trace`, `u.debug`, `u.info`, `u.warning`, `u.error` e `u.fatal`,
   com um vocabulário único:
   - `TRACE` — tudo de `DEBUG` mais o stack trace; toda exceção registrada em
     qualquer nível carrega o stack.
   - `DEBUG` — entrada de todo handler e informação importante de diagnóstico;
     componentes globais de apoio (HTTP, subprocesso, CLI, hooks) registram
     automaticamente na entrada.
   - `INFO` — chamadas normais e informativas.
   - `WARNING` — algo errado sem impacto no funcionamento; o trabalho continua.
   - `ERROR` — falha recuperada por uma regra; o resultado declara o que não foi feito.
   - `FATAL` — processo abortado; reservado à falha grave.
4. Falha grave é só corrupção ou perda de dados, invariante violada, estado inseguro, ou
   falha não classificada sem resultado declarado. Só ela emite `FATAL` e aborta.
5. Silenciamento é proibido: a causa permanece tipada e observável no resultado ou no
   log. Um fallback que apaga a causa, `except` vazio ou equivalente não é tratamento.
6. O teste de contrato cobre o caminho esperado e prova que o processo continua e que a
   severidade e a causa foram emitidas.

## Consequences

`rules/runtime/expected-errors.md` é a regra vinculante. Serviços e CLIs que
abortam numa condição esperada, engolem a causa ou inventam um segundo logger são
corrigidos no dono. A superfície `u.trace|debug|info|warning|error|fatal` pertence à
ferramenta nativa: se `u.info`, `u.error` ou `u.fatal` ainda não existirem no pin, a
capacidade é adicionada no upstream, nunca reimplementada no projeto consumidor. A
regra é sempre ativa e vale para toda sessão, projeto e worktree.
