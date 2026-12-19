---
description: Achados reproduzíveis de scanner bloqueiam o fechamento até corrigidos e reexecutados limpos
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0019] Achados de segurança bloqueiam fechamento

Todo achado reproduzível de um scanner lançado, em qualquer severidade, bloqueia o
fechamento até sua fonte dona ser corrigida e uma reexecução limpa desse scanner provar,
com a decisão e a evidência no item do tracker. Arquivos `docs/security/*-triage.md` do
projeto são relatórios de evidência, nunca trackers de tarefa. Uma classificação de
falso-positivo ou compatibilidade precisa de prova reproduzível, medida para
compatibilidade contra o suporte de linguagem e runtime declarado pelo projeto, e da
autorização explícita do operador após discussão. Aceitação de risco, arquivos de
ignore, supressões inline como `nosemgrep`, códigos de saída mascarados, código velho
vulnerável e novo lado a lado, uma mudança de imagem base não verificada, e limitar,
rebaixar ou substituir o scanner nunca fecham um achado.
