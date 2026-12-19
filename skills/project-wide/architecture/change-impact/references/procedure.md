# Procedimento de impacto de mudança

## 1. Enquadre o pedido

- Qual operação muda: código, dados/schema, interface pública, autenticação,
  configuração, documento de governança ou deploy.
- Qual é a autorização: o recorte exato do bead ou do pedido. Fora dele, pare.
- Qual é o critério de correção: o teste, o gate ou o contrato que precisa
  continuar verde.

## 2. Colete as fontes

1. Documentação do projeto e ADRs que afirmam o comportamento atual.
2. O código na ponta da integração, com o grafo de dependências do projeto
   (`$crg` quando disponível) e as ferramentas do dono.
3. Schema, migrações, contratos públicos e fixtures.
4. Testes que cobrem o trecho, e o comando nativo de cada conjunto afetado.
5. Passos de release, publicação e rollback.

O que não pôde ser lido é registrado como não verificado, com o motivo.

## 3. Mapeie por área

| Área | Como provar | Saída |
| --- | --- | --- |
| Chamadas | grafo, importadores, referências | arquivos e símbolos afetados |
| Dados | schema, migrações, fixtures | campos e dados que mudam |
| Contrato | interface pública, versão, consumidores | quebra e janela de compatibilidade |
| Testes | suíte existente por impacto | conjunto estreito a rodar |
| Documentação | docs e ADRs que afirmam o fato | linhas a corrigir |
| Deploy | release, configuração, serviço | superfícies a publicar |
| Rollback | reversão exata do diff e dos dados | passo de recuperação |

## 4. Classifique com honestidade

- **Afetado**: existe evidência (caminho, linha, saída de comando).
- **Sem impacto**: existe motivo verificado, não ausência de busca.
- **Não verificado**: diga o que falta e como obter.

O mais antigo perde o desempate: prevalece a afirmação mais recente e datada;
histórico é preservado, não apagado.

## 5. Antes de implementar

Se a superfície exceder o recorte autorizado, pare e escale com a lista. Não
alargue o escopo por conta própria e não reduza a validação exigida para
"fechar".

## 6. Depois do diff

- Compare o diff real com o planejado, área por área.
- Nomeie o que apareceu fora do plano e o risco restante.
- Rode só o conjunto estreito de verificação que o impacto justifica; o gate
  completo segue a regra de execução do projeto, uma vez.
- Registre a evidência no bead, e a memória durável no OpenViking.

## 7. Formato da resposta

Uma tabela por área com evidência, a lista de não verificados e, no fim, a
reconciliação (planejado × entregue) e o próximo passo exato.
