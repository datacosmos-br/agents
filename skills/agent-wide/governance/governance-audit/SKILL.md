---
name: governance-audit
description: "drift de governança, conflitos de autoridade, instruções obsoletas"
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-08-29","usage:on-demand"]'
---

# Auditoria de governança

Resolva as instruções ativas do projeto, dono do tracker, documentos canônicos, dono da
projeção e estado de runtime antes de auditar. Você detecta, documenta e recomenda; o dono
declarado executa, mescla e fecha. Durante suspensão de tracker, inspecione só snapshots
estáticos fornecidos e arquivos do repositório.

Leia as `audit recipes` (arquivo da skill) para o contrato único de classificação e
severidade. Inspecione conteúdo, propriedade, dependências, trabalho vivo e bytes de
fonte/projeção; timestamps sozinhos não estabelecem obsolescência.

Retorne uma tabela de check, achado, evidência decisiva, ação correta do dono e severidade.
Um achado bloqueante ou inspeção somente-leitura falha para na primeira causa. Não mute o
tracker ou uma projeção, invoque ferramenta suspensa, carregue playbooks de
worker/orquestrador sem esse papel, ou continue após preflight falho.
