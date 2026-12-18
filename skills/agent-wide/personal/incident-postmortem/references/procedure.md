# Procedimento

## Durante o incidente

1. **Impacto.** Quem e o que está afetado, desde quando, com número quando existir. Isso
   decide a urgência; não use escala fixa de severidade.
2. **Restauração primeiro.** Runtime quebrado é restaurado antes de outro trabalho
   (lei 10). Corrija à frente; nunca reverta (`$fix-forward`). Uma mitigação provisória
   declara quem a remove e quando.
3. **Comunicação.** Atualização curta e regular, no canal que o operador definiu: o que
   acontece, quem sofre, o que está sendo feito, quando vem a próxima. Sem causa não
   provada.
4. **Registro vivo.** Cada ação e cada hora vão para o registro do incidente, em um fuso
   só, com comando, exit e saída decisiva: a bead onde Beads está selecionado
   (`rules/workflow/beads-traceability.md`), senão o PR ou o registro de landing; o
   handoff só aponta para ele, sem criar tracker substituto. Essa linha do tempo
   alimenta o postmortem.
5. **Fim.** Restaurado só quando a entrada real do serviço responde, com prova no turno
   (lei 9), e há janela de observação declarada.

## Postmortem

Escreva em até alguns dias, com a memória fresca, a partir do registro do incidente e
dos logs. Campos, na ordem: título, data, autores, estado, resumo, impacto, causa raiz,
gatilho, resolução, detecção, ações, lições, linha do tempo, material de apoio.

- **Resumo**: uma ou duas frases: o que falhou, por quanto tempo, em que condição.
- **Impacto**: números com unidade; estimativa vem rotulada. "Grande" sem número não
  vale.
- **Causa raiz e gatilho** são campos separados. A causa é a condição latente; o
  gatilho, o evento que a expôs. Aprofunde até a causa gerar ações (cinco porquês);
  "erro humano" indica que o sistema não impediu o erro: nomeie essa lacuna.
- **Detecção**: como se soube. Se uma pessoa viu antes do monitoramento, isso é uma
  lacuna e gera ação.
- **Resolução**: um passo por linha, em ordem.
- **Linha do tempo**: um fuso declarado no cabeçalho, `HH:MM` por entrada, marcando
  início do impacto, fim do impacto e fim do incidente; comece antes do impacto.
- **Linguagem**: descreva o que falhou, não quem. Sem "descuidado", "ignorou", "deveria
  saber", nem adjetivos dramáticos; troque por dado verificável. Nomes só como autores.
- **Ações**: tabela ação | tipo (prevenir, mitigar, detectar, reparar, investigar,
  processo) | dono único | bead (se selecionado) | estado. Cada uma termina em algo
  verificável; nada de "melhorar" ou "ter mais cuidado". Prefira mudar sistema e
  automação a pedir atenção de gente. Ao menos uma prevenir ou mitigar por causa.
- **Lições**: o que correu bem, o que correu mal, onde houve sorte.
- **Material de apoio**: links para logs, painéis e conversa; não cole log bruto.

## Fecho

- Um revisor independente, de contexto novo, recebe só o postmortem e o registro do
  incidente e responde: o impacto está completo, a causa é profunda o bastante, o plano
  de ação está na prioridade certa. Postmortem sem revisão não conta como entregue.
- Onde Beads está selecionado, cada ação vira bead (`discovered-from` a bead do
  incidente); sem seleção, as ações ficam no PR ou handoff. Em ambos são integradas pelo
  ciclo normal; a lição que muda governança corrige o texto dono (`$op-learning`, lei
  12).
- O registro da sessão do incidente segue `commands/governance/record-session.md`.
