# Compactação estratégica

Ative quando uma sessão longa precisa de fronteira de contexto durável ou pacote de
recuperação. Leia o [procedimento de compactação](compaction-procedure.md) antes de
compactar e faça isso só numa fronteira lógica comprovada. Não use compactação para
esconder gates vermelhos, WIP não publicado ou decisão de dono não resolvida. Quando um
handoff tem plano em arquivo, transfira por `plan-handoff`, não por transcrição da fonte.
