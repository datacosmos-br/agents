---
description: Testes confirmam o comportamento de runtime pretendido por interfaces públicas
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
globs:
  - "**/tests/**"
  - "**/*test*.py"
---

# [R0022] Testes observáveis

Resultados esperados vêm do contrato público, nunca do código sob teste, e valores de
configuração são lidos do seu dono, nunca congelados. Testes nunca duplicam código de
produção: builders e fixtures declaram só dados de cenário, nunca asseram, e nunca
reimplementam o que a produção computa (memória de tracker
`operator-order-2026-11-05-tests-never-duplicate-production`). Um mock, patch, fake,
acesso privado ou asserção de implementação é substituído por cobertura comportamental
pública dos mesmos cenários de falha, ou removido. Testes unitários não abrem socket,
escrevem só dentro do armazenamento de fixture e restauram qualquer ambiente que mudem.
Um teste vermelho é corrigido no seu contrato, nunca por asserções mais fracas, xfail ou
cobertura menor. Quando a produção é o lado errado, a produção é reparada no seu dono e
um teste de comportamento público a protege; um teste nunca espera um defeito (memória
de tracker `operator-order-2026-11-12-fix-production-never-test-the-defect`). Warnings,
coleta zero, ferramenta ou relatório ausente, e uma suíte selecionada que não rodou são
vermelhos; um skip é vermelho a menos que seja o pré-requisito de disponibilidade
declarado pelo projeto, reportado como não atendido. Um setup custoso é construído uma
vez, antes do relógio do teste, e cada teste ganha seu próprio namespace ou cópia. A
suíte inteira termina em 240 s, um teste declarado slow em 20 s e qualquer outro teste
em 2 s, setup e teardown incluídos; uma mudança nunca aumenta o tempo total da suíte, e
um limite nunca é aumentado para fazer um teste passar (memória de tracker
`operator-order-2026-11-15-test-time-limits`). Um teste que ainda passaria com o
comportamento quebrado é removido. Dados de cenário, fixtures e constantes têm cada um
um dono no namespace de teste e no seu `conftest`; um arquivo de teste nunca os
redeclara; o resto é a [lei](../law.md).
