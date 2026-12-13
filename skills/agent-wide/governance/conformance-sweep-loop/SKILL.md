---
name: conformance-sweep-loop
description: "Repara violações por classe em ondas dentro do escopo autorizado, declaração primeiro. USE FOR: varredura de conformidade, bump de dependência ou mapa de reparo cobrir muitos arquivos."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-10-01","usage:on-demand"]'
  version: 1.0.0
---

# Loop de varredura de conformidade

Use este procedimento para reparo por classe-onda dentro do escopo autorizado atual.
Execução universal, aplicabilidade, prazos e classificação de resultado permanecem com
seus donos de regra. Componha $make-check para seleção de comando nativo e
$verification-loop para evidência; este procedimento não introduz rota de ferramenta crua.

1. Leia as declarações do projeto selecionado, donos de implementação, consumidores, WIP
   atual e relatório de gate nativo. Estabeleça o escopo declarado completo antes de
   classificar achados; testes, exemplos e scripts não são excluídos só por estarem fora
   da fonte de produção.
2. Agrupe achados por causa compartilhada. Selecione uma correção no nível do dono com seu
   fechamento completo de consumidores, reutilizando a implementação existente de camada
   inferior. Remova wrappers de passagem, conversões duplicadas e caminhos superados.
   Aplique o contrato de tipagem e composição do próprio projeto; esta skill global não
   impõe estrutura de facade FLEXT a outro projeto.
3. Execute pelos verbos declarados de reparo/geração da raiz. Resolva recursos de regra do
   seu catálogo tipado atual. Nem seletores CLI históricos, diretórios pessoais de regra
   nem um comando de profiling inventado são entradas.
4. Exercite comportamento público, ponto fixo de geração e gates nativos exigidos. CRG
   enriquece descoberta só quando o host selecionado o fornece e a tarefa seleciona essa
   integração; componha $crg pelo boundary público desse host. Sua ausência nunca autoriza
   outro motor nem substitui a prova exigida.
   Classes independentes com donos e paths de escrita disjuntos podem ir a makers
   paralelos por $dispatch-agent, uma classe por agente e checkout; o mesmo dono nunca
   tem dois escritores.
5. Revise e integre a fatia validada completa pelo contrato Git global. Mantenha um
   candidato atual e retenha evidência causal quando um gate falha. Continue a correção no
   dono dentro da mesma unidade autorizada.

Para defeito de dependência, inspecione a revisão upstream declarada antes de criar outra
implementação. Faça upgrade só pelo dono de upgrade do projeto consumidor, depois prove o
artefato instalado e a identidade do interpretador. Um cache velho presumido não justifica
exclusão incondicional de cache ou outro instalador.

Um incidente vivo segue seu dono de runtime selecionado antes de uma varredura de dívida.
Leia status por essa superfície pública; esta skill não concede restart de daemon,
ativação, override de endpoint ou mutação de topologia.
