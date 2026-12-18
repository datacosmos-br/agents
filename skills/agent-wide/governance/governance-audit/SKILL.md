---
name: governance-audit
description: "Detecta e documenta drift entre instruções, docs, tracker e runtime, recomendando ao dono. USE FOR: conflito de autoridade, instrução obsoleta ou suspeita de drift de governança."
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
---

# [S0008] Auditoria de governança

Resolva as instruções ativas do projeto, dono do tracker, documentos canônicos, dono da
projeção e estado de runtime antes de auditar. Você detecta, documenta e recomenda; o dono
declarado executa, mescla e fecha. Durante suspensão de tracker, inspecione só snapshots
estáticos fornecidos e arquivos do repositório.

Leia os [roteiros de auditoria](references/audit-recipes.md) para o contrato único de classificação e
severidade. Inspecione conteúdo, propriedade, dependências, trabalho vivo e bytes de
fonte/projeção; timestamps sozinhos não estabelecem obsolescência. Duas classes recorrentes:
projeção instalada mais velha que a geração ativa (compare conteúdo, não timestamp) e
arquivo pinado que bloqueia o próprio gerador (por exemplo o lock do OpenMoat); o dono é o
operador e o achado cita o comando exato que libera, nunca um contorno.

Retorne uma tabela de check, achado, evidência decisiva, ação correta do dono e severidade.
Um achado bloqueante ou inspeção somente-leitura falha na primeira causa. Não mute o
tracker ou uma projeção, invoque ferramenta suspensa, carregue playbooks de
worker/orquestrador sem esse papel, ou continue após preflight falho.
