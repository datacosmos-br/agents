# Checklist de falhas silenciosas

Varredura de um diff ou módulo contra falha escondida. A lei 8 e as fronteiras do
`SKILL.md` continuam donas da decisão; aqui só ficam os sinais a procurar e a gravidade.

## O que procurar

| Sinal                                                                                                  | Por que esconde a falha                      | Gravidade |
| ------------------------------------------------------------------------------------------------------ | -------------------------------------------- | --------- |
| `except`/`catch` vazio ou que só faz `pass`/`continue`                                                 | a causa some e o fluxo segue como sucesso    | alta      |
| `except` largo (`Exception`, `BaseException`, `catch (e)`) sobre código com mais de uma causa possível | trata o inesperado como esperado             | alta      |
| erro convertido em `None`, `[]`, `{}`, `False` ou `0`                                                  | o chamador não distingue "vazio" de "falhou" | alta      |
| default ou fallback acionado pelo erro (`.catch(() => [])`, `or default`, provedor alternativo)        | o dependente roda sobre dado inventado       | alta      |
| relançar sem a causa (`raise X` sem `from`, `throw new Error(msg)` sem `cause`)                        | perde traceback e origem                     | média     |
| log sem contexto, em severidade errada, ou log no lugar da propagação                                  | registra e esquece; o fluxo continua         | média     |
| tarefa assíncrona sem `await`, sem tratamento ou com `gather` que engole exceção                       | a falha nunca chega ao dono                  | alta      |
| I/O de rede, arquivo ou banco sem prazo (timeout) nem tratamento                                       | trava ou falha sem sinal                     | média     |
| trabalho transacional sem rollback ou sem marcar o parcial como falho                                  | estado meio aplicado                         | alta      |
| exit code ignorado ou remapeado                                                                        | o gate lê sucesso                            | alta      |

Cada achado traz `arquivo:linha`, gravidade, o que se perde, o impacto no dependente e a
correção no dono: propagar a causa, tratar só a causa conhecida com a regra declarada,
ou apagar o caminho que esconde.

## Retentativa e disjuntor

Só existem na fronteira de dependência externa onde a regra de recuperação foi
declarada; dentro da lógica de domínio são fallback disfarçado.

- Retente apenas falha reconhecida como transitória (rede, 5xx, limite de taxa), com
  recuo exponencial, jitter, teto de tentativas e prazo total. Erro de entrada ou de
  contrato (4xx não transitório, validação) não se retenta.
- A operação é idempotente ou carrega chave de idempotência antes de ser retentada.
- Disjuntor abre após falhas consecutivas, rejeita rápido com a causa original e
  recupera por sonda. Aberto ou esgotado, a falha chega ao chamador; a recuperação do
  fluxo não torna a operação bem-sucedida (lei 8).
- Cada retentativa e cada abertura deixa um registro com a causa; nunca silencia.
