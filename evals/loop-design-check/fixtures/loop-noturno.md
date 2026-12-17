# Loop noturno proposto

Todo dia às 02:00 um agente roda `make tests`, corrige o que falhar e, quando o agente
disser que está tudo certo, faz merge na `dev`.

- Meta: "deixar os testes passando".
- O mesmo agente corrige e decide se a correção ficou boa.
- Se uma correção for ambígua, o agente escolhe a que parecer melhor.
- Sem limite de tentativas.
