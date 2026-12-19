---
name: fail-fast
description: "Faz falhas aparecerem com a causa original em vez de serem escondidas. USE FOR: código engolir exceção, usar fallback, mascarar erro ou revisar tratamento de erro, retentativa e disjuntor. DO NOT USE FOR: tipagem de erro de domínio sem decisão de fronteira."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","usage:router"]'
  version: 2.0.0
---

# [S0102] Fail Fast

Identifique a operação, seu dono e a fronteira: API, serviço ou CLI. Aplique
`rules/law.md` lei 8; não imponha saída de processo à API nem encerre trabalho
saudável cuja continuação já esteja declarada.

- Remova caminhos que escondem falha: causa descartada, exit ignorado, sucesso
  em cache ou parcial e recuperação inventada. Preserve recuperação e failover
  declarados; sem regra de tratamento, propague a causa original.
- Confira pré-requisitos antes de efeitos; publique somente após o produtor e
  sua validação passarem.
- Mantenha o resultado de cada operação independente. Recuperar o fluxo não
  torna a operação bem-sucedida; seus dependentes continuam bloqueados.
- Valide a fronteira real: API conserva causa e chamador; serviço/CLI aplica a
  regra conhecida; o dono do processo decide continuidade, severidade e saída.
  Exija evidência aplicável à fronteira afetada: recuperação declarada, falha
  final da CLI ou encerramento grave do daemon, sem duplicar logs ou ocultar
  exit/traceback.

Resultado opcional tipado, placeholder de carregamento ou default resolvido pelo
dono antes da falha não é fallback.

Para varrer um diff atrás de falha escondida (catch vazio ou largo, erro virado em valor
vazio, default acionado pelo erro, causa perdida, async sem dono, exit ignorado) e para
retentativa com recuo e jitter ou disjuntor, que só valem na fronteira externa com regra
declarada, use o [checklist](references/silent-failures.md).
