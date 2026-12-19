# Procedimento

## 1. Preserve a evidência

- Leia a saída completa. Se veio filtrada ou truncada, recupere o bruto por leitura
  delimitada; sem o bruto, o diagnóstico é inconclusivo.
- Não repita um efeito colateral só para recuperar saída. Redija segredos antes de
  citar.
- Registre o comando, o diretório, o exit e a primeira falha causal (lei 1).

## 2. Cheque o instrumento

A medida errada custa mais horas que o código errado.

- Pergunte o que a ferramenta mostraria se o sistema estivesse saudável; se for o mesmo,
  ela não sustenta a conclusão.
- Prove o detector num caso bom conhecido. Confira contagem, não só exit: zero testes
  coletados, índice com atraso e presença numa lista não provam funcionamento.
- Hipótese de ambiente só depois de reproduzida e isolada (lei 13); até lá a falha é do
  consumidor.

## 3. Delimite o sintoma

- Qual camada é dona do sintoma? A ferramenta que o relatou costuma ser inocente.
- A entrada chegou? Efeito sem causa disparada não distingue sistema quebrado de não
  iniciado.
- Sintoma que muda sem mudança de código aponta para ordem de execução e estado
  compartilhado, não para regressão em movimento.
- Compare com um caminho que funciona e com a última revisão boa; mudança recente é
  pista, não causa presumida.

## 4. Laço de reprodução

O laço é um comando já executado na entrada real que fica vermelho com o sintoma exato
do operador (lei 9), não um teste novo escrito antes. Formas, da mais direta à mais
indireta: CLI com fixture, requisição ao serviço em execução, replay de um artefato
capturado, harness mínimo, bisseção automática entre dois estados, comparação entre
versões ou configurações.

Aperte o laço até ser rápido, determinístico e executável sem humano. Falha
intermitente: o alvo é elevar a taxa de reprodução (repetir, paralelizar, estreitar a
janela), não um repro limpo. Depois reduza o cenário um elemento por vez até todo o que
resta ser necessário para o vermelho.

Sem laço possível, pare: liste o que tentou e peça acesso ao ambiente que reproduz, um
artefato capturado e redigido, ou permissão para instrumentar. Não proponha correção.

## 5. Hipóteses

Escreva três a cinco hipóteses, da mais provável à menos, cada uma como previsão: se X é
a causa, mudar Y faz o sintoma sumir. Sem previsão, descarte ou afie. Com o operador
presente, mostre o ranking uma vez, sem bloquear.

- Uma teoria que explica só parte das observações não é a causa.
- Duas correções que falham no mesmo teste partilham uma premissa: teste a premissa.
- Hipótese descartada que volta com evidência nova é testada de novo.
- Quando dois mecanismos explicam o sintoma, ache o único artefato que os separa.

## 6. Sondas

Uma variável por sonda, cada uma ligada a uma previsão. Prefira observação somente
leitura e depurador a logs; nunca logar tudo e filtrar. Marque cada log temporário com
um prefixo único (`[DEBUG-a4f2]`) para removê-los com uma busca. Desempenho: meça a
linha de base com o perfilador nativo antes de qualquer hipótese (lei 1).

## 7. Corrija no dono

Rastreie o valor ruim até a primeira decisão errada, atravessando fronteiras. Antes de
escolher o lugar, liste os chamadores do código implicado e o invariante que partilham;
conserte o invariante, não um chamador, e cubra os caminhos irmãos que a mesma causa
atinge. Menor mudança no nível da causa, apagando-a (lei 6): sem retry, tratamento que
engole a falha ou fallback (lei 8).

Após três correções falhas na mesma abordagem, pare: relate a evidência e a incerteza e
reconsidere o desenho.

## 8. Prove e feche

1. Repita o laço original, não o minimizado, contra o dono corrigido, quando for
   idempotente ou isolado; se mutar estado, valide o mesmo caso por replay seguro,
   fixture ou harness sem efeitos colaterais.
2. Fixe a regressão pelo `$tdd-workflow`, depois da prova de runtime, em fronteira
   estável. Sem fronteira estável possível, registre a ausência como achado.
3. Remova as sondas por busca do prefixo e apague protótipos descartáveis.
4. Registre o comando, o diretório, o exit e a hipótese confirmada na bead, se Beads
   estiver selecionado (`rules/workflow/beads-traceability.md`), senão no PR ou handoff;
   o commit ou o PR a repete para o próximo depurador.
5. Falha não reproduzível localmente (produção): acorde um oráculo substituto e registre
   ambiente, chave de correlação, estado antes, estado depois e janela de observação.
