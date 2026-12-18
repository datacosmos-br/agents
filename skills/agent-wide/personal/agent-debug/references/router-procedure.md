# Depuração por Introspecção de Agente — Procedimento

Use esta skill quando uma execução de agente está falhando repetidamente, consumindo
tokens sem progresso, entrando em loop nas mesmas ferramentas ou se desviando da tarefa
pretendida.

Isto é uma skill de workflow, não um runtime oculto. Ela ensina o agente a depurar a si
mesmo sistematicamente antes de escalar para um humano.

## Quando Ativar

- Falhas de limite máximo de chamadas de ferramenta / loop
- Tentativas repetidas sem progresso
- Crescimento de contexto ou deriva de prompt que começa a degradar a qualidade da saída
- Divergência de estado do sistema de arquivos ou do ambiente entre expectativa e
  realidade
- Falhas de ferramenta que exigem uma verificação discriminante somente leitura antes de
  qualquer correção

## Fronteiras de Escopo

Ative esta skill para:

- capturar a primeira falha causal antes de tomar outra ação
- diagnosticar padrões comuns de falha específicos de agente
- aplicar ações de recuperação contidas
- produzir um relatório de depuração estruturado e legível por humanos

Não use esta skill como fonte primária para:

- verificação de funcionalidade após mudanças de código; use `verification-loop`
- depuração específica de framework quando já existe uma skill de tecnologia mais
  estreita
- promessas de runtime que o harness atual não consegue impor automaticamente

## Loop de Quatro Fases

### Fase 1: Captura da Falha

Antes de tentar recuperar, registre a falha com precisão.

Capture:

- tipo de erro, mensagem e stack trace quando disponíveis
- última sequência significativa de chamadas de ferramenta
- o que o agente estava tentando fazer
- pressão atual de contexto: prompts repetidos, logs colados superdimensionados, planos
  duplicados, ou notas descontroladas
- suposições atuais de ambiente: cwd, branch, estado de serviço relevante, arquivos
  esperados

Modelo mínimo de captura:

```markdown
## Captura da Falha

- Sessão / tarefa:
- Objetivo em andamento:
- Erro:
- Último passo bem-sucedido:
- Última ferramenta / comando com falha:
- Padrão repetido observado:
- Suposições de ambiente a verificar:
```

### Fase 2: Diagnóstico de Causa Raiz

Associe a falha a um padrão conhecido antes de mudar qualquer coisa.

| Padrão                                                    | Causa provável                                              | Verificação                                                                       |
| --------------------------------------------------------- | ----------------------------------------------------------- | --------------------------------------------------------------------------------- |
| Máximo de chamadas de ferramenta / mesmo comando repetido | loop ou caminho de observador sem saída                     | inspecione as últimas N chamadas de ferramenta em busca de repetição              |
| Overflow de contexto / raciocínio degradado               | notas ilimitadas, planos repetidos, logs superdimensionados | inspecione o contexto recente em busca de duplicação e volume de baixo sinal      |
| `ECONNREFUSED` / timeout                                  | caminho de serviço selecionado falhou                       | preserve o erro causal e verifique o endpoint configurado em modo somente leitura |
| `429` / esgotamento de cota                               | caminho externo selecionado está indisponível               | preserve a resposta e pare sem outra solicitação                                  |
| arquivo ausente após escrita / diff obsoleto              | corrida, cwd errado ou deriva de branch                     | reverifique caminho, cwd, git status e existência real do arquivo                 |
| testes ainda falhando após a "correção"                   | hipótese errada                                             | isole o teste exato que falha e refaça a derivação do bug                         |
| loop longo com mensagens repetidas                        | a mensagem de progresso não prova mudança de estado         | compare o estado real antes e depois de cada fase                                 |
| loop que reinicia o próprio guard de ciclo                | a iteração descartada remove o estado já visitado           | prove se a iteração seguinte muda as entradas; senão nunca converge               |

Sondagem de loop, antes de qualquer corte de custo:

- instrumente o hash do estado nas fronteiras (antes/depois de cada fase e da
  captura) e registre o chamador de cada comparação de estado; não conclua nada
  pelas mensagens de progresso
- se a iteração descartada apaga o próprio estado do guard de ciclo, prove que a
  próxima iteração muda as entradas; caso contrário o loop é infinito por
  construção
- meça o custo por iteração com o perfil nativo antes de propor otimização, e
  rejeite hipóteses por medição (por exemplo, idempotência de uma fase) em vez de
  por leitura

Perguntas de diagnóstico:

- isto é uma falha de lógica, falha de estado, falha de ambiente ou falha de política?
- o agente perdeu o objetivo real e começou a otimizar a subtarefa errada?
- qual evidência exata distingue a hipótese principal das alternativas?
- qual é a menor ação reversível que validaria o diagnóstico?

Para processos descontrolados de shell, interpretador, carregador ou agente, leia o
[procedimento de análise de processos](process-forensics.md) antes da contenção. Ele é
dono da atribuição do produtor, da descoberta de persistência e das fronteiras estreitas
de processo/arquivo.

### Fase 3: Recuperação Contida

Execute exatamente uma verificação somente leitura que discrimine a hipótese escolhida.
Se ela falhar, preserve essa falha causal e pare. Se ela passar, faça o preflight
completo da única correção autorizada antes de aplicá-la.

Ações seguras de recuperação:

- pare tentativas repetidas e reafirme a hipótese
- reduza o contexto de baixo sinal e mantenha apenas o objetivo ativo, os bloqueios e a
  evidência
- reverifique o estado real do sistema de arquivos / branch / processo
- estreite a tarefa para um único comando com falha, um arquivo ou um teste
- troque o raciocínio especulativo por observação direta
- escale para um humano quando a falha for de alto risco ou bloqueada externamente

Não afirme ações de auto-cura não suportadas como "resetar o estado do agente" ou
"atualizar a configuração do harness", a menos que você esteja realmente fazendo isso
por meio de ferramentas reais no ambiente atual.

Checklist de recuperação contida:

```markdown
## Ação de Recuperação

- Diagnóstico escolhido:
- Menor ação tomada:
- Por que isto é seguro:
- Qual evidência provaria que a correção funcionou:
```

### Fase 4: Relatório de Introspecção

Termine com um relatório que torne a recuperação legível para o próximo agente ou
humano.

```markdown
## Relatório de Autodepuração do Agente (Agent Self-Debug Report)

- Sessão / tarefa:
- Falha:
- Causa raiz:
- Ação de recuperação:
- Resultado: sucesso | bloqueado
- Risco de consumo de tokens / tempo:
- Acompanhamento preventivo após a resolução da falha atual:
- Mudança preventiva a codificar depois:
```

## Heurísticas de Recuperação

Prefira estas intervenções, nesta ordem:

1. Reafirme o objetivo real em uma frase.
2. Verifique o estado do mundo em vez de confiar na memória.
3. Reduza o escopo que falha.
4. Execute uma verificação discriminante.
5. Só então aplique a única correção autorizada.

Padrão ruim:

- repetir a mesma ação que falhou com uma redação ligeiramente diferente

Padrão bom:

- capturar a falha
- classificar o padrão
- executar uma verificação direta
- mudar o plano apenas se a verificação apoiar isso

## Integração

- Use `verification-loop` após a recuperação se o código foi alterado.
- Registre uma mudança preventiva durável apenas depois que a falha atual e cada
  efeito atribuível forem resolvidos por meio do dono declarado do projeto ativo.

## Padrão de Saída

Quando esta skill está ativa, não termine com "eu consertei" sozinho.

Sempre forneça:

- o padrão de falha
- a hipótese de causa raiz
- a ação de recuperação
- a evidência de que a situação está agora melhor ou ainda bloqueada
