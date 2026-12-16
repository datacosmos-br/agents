# Compactação estratégica de contexto

## Uso

Compacte quando a pressão de contexto é alta e uma fase terminou: pesquisa virou plano
aprovado, incremento integrado fechou, ou a próxima ação pertence a um problema
materialmente diferente.

Não compacte enquanto um comando, edição, resolução de conflito, diagnóstico, review ou
decisão não registrada estiver em voo.

Valide o registro completo de continuação e seu dono durável antes de invocar a única
ação
de compactação selecionada do harness. Contexto faltante, conflitante ou só transitório
para sem compactar; nunca substitua por superfície de persistência inventada ou pacote
de
recuperação reduzido.

## Teste de fronteira

Antes de sugerir a ação de compactação do harness ativo, prove tudo isto:

1. A fase atual tem resultado decisivo, não apenas tempo decorrido ou muitas chamadas de
   ferramenta.
2. Intenção, restrições, paths tocados, donos, evidência, bloqueios e a próxima ação
   exata
   estão armazenados na superfície durável autorizada do repositório.
3. Nenhum segredo, edição parcial, saída de terminal transitória ou correção não
   registrada
   do operador é a única cópia de contexto exigido.
4. A próxima fase consegue reler sua autoridade e o estado do repositório sem adivinhar.

## Registro de continuação

Preserve só fatos verificados:

- objetivo e exclusões;
- branch atual e alvo de integração;
- WIP mudado e atribuído;
- comandos, exits e saída decisiva;
- bloqueios ativos e decisões não resolvidas;
- próxima ação do dono e evidência invalidada que deve ser reexecutada.

Mantenha o registro mínimo e apoiado em referências: identifique cada dono canônico,
path
e revisão da fonte atual, checkout e ref de integração atuais, comando/cwd/exit do gate
medido e a próxima ação exata. Para fatos mutáveis registre quando e contra qual revisão
foram verificados; fonte, ref ou entrada mudada invalida só a evidência dependente. Link
a
evidência completa em vez de copiar transcrições ou inventários. Reuse o tracker
selecionado ou a superfície de plano/PR já autorizada pelo operador; nunca introduza um
ledger de status paralelo.

Após a compactação, recarregue a lei do projeto, o registro durável e o estado vivo do
repositório. Trate resumos como navegação, nunca como substituto de arquivos atuais ou
evidência de runtime. Recarregue donos referenciados e cheque frescor primeiro; repita
descoberta só onde uma dependência mudou, evidência falta ou uma alegação não casa mais
com
o estado medido.

Persista o registro completo antes da compactação como uma fronteira atômica. Se essa
escrita falhar, propague a causa e deixe o contexto ativo intacto.
