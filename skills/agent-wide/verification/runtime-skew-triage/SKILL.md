---
name: runtime-skew-triage
description: "Triagem de skew entre daemon publicador e binário de longa duração no systemd. USE FOR: a publicação falhar após redeploy, upgrade ou restart, com 4xx/5xx, conflito CAS ou serviço ativo mas morto."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0008","effective:2026-09-11","usage:router"]'
  version: 1.0.0
---

# [S0062] Triagem de skew de runtime

Use quando um daemon que publica configuração para um binário de longa duração falha
após redeploy, upgrade ou restart — 4xx/5xx na publicação, conflitos CAS ou serviços
"ativos mas mortos".

## Quando se aplica

- Publicador e binário discordam numa constante de schema/versão (`v2 is required`,
  `unsupported schema-version`, digest mismatch).
- Um serviço reporta ativo mas sua porta está fechada ou endpoint 5xx.
- Um estágio compare-and-swap rejeita fatos que o próprio publicador mutou no meio do
  ciclo (sondas, health checks).
- Um arquivo de transação/intenção persistido de uma era anterior de binário envenena
  toda leitura até ser removido à mão.

## Sequência (cada passo é evidência, não conjectura)

1. **Prove o par.** Binário `--version` + strings de schema embutidas; constante-fonte
   do publicador E constante do dist implantado. Skew encontrado → reconcilie antes de
   qualquer outra hipótese.
2. **Prove runtime, não estado de unit.** Porta escutando + uma chamada real de
   endpoint. Uma unit `active (exited)` é escrituração, não prova (`rules/law.md` item
   9).
3. **Mapeie a cadeia completa de asserts** do caminho de publicação (identidade →
   subconjunto CAS → geração → parse → schema → subconjunto de credenciais → readback)
   com dono e classe de falha por assert. Prediga onde o fix atual deslocará o sintoma.
4. **Roteie estado de transação órfão ao seu dono.** Uma intenção persistida de um
   binário anterior é defeito do dono do transaction-store, que a rejeita com erro
   tipado e é dono da sua remoção; nenhuma cópia de quarentena é mantida
   (`rules/storage.md`).
5. **Corrija no dono, fix-forward.** Classes de fato voláteis (saúde, cota, suspensão,
   ativos derivados de credencial) pertencem ao conjunto volátil do CAS, não ao
   congelamento de snapshot; a causa raiz de uma corrida é a não atomicidade
   fetch→publish.
6. **Feche com evidência na bead**: comandos exatos, exit codes, e o mapa da cadeia
   atualizado com qual assert falha agora (ou nenhum).

Uma hipótese por vez, mudando uma variável e reproduzindo a falha antes e depois. Duas
correções sem efeito voltam ao passo 3: o mapa da cadeia está errado, não o próximo
palpite.

## Anti-padrões

- Redeployar dist da fonte sem comprovar de novo a compatibilidade do binário.
- Confiar em `systemctl is-active` duas vezes antes de checar a porta.
- Diff de blob inteiro quando um diff por campo isola a causa numa leitura.
- Loops de retry do daemon para absorver uma corrida que o publicador deveria corrigir
  no ciclo.
