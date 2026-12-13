---
name: verification-loop
description: "Prova no menor runtime real antes de alegar pronto, com gates nativos. USE FOR: afirmar que uma mudança funciona, passou ou está concluída."
license: MIT
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","usage:router"]'
  version: 2.0.0
---

# Loop de verificação

Antes de alegar que uma mudança funciona, está pronta ou concluída, prove no menor runtime
real (`rules/law.md` lei 9). Hooks nativos e CI de integração rodam os gates declarados
(`rules/workflow/canonical-commands.md`).

- Cada alegação carrega evidência da lei 1 deste turno; uma execução que não executou nada
  não é passe.
- Uma correção de defeito não trivial traz um teste que falha sem ela: aparte só as linhas
  da correção como patch contra a base, rode o teste, veja falhar, restaure (nunca
  `git stash`). Teste que passa nos dois estados não fixa nada; em projeto compilado, leia
  a linha de build antes de crer no veredito e recompile após restaurar.
- Nunca edite, enfraqueça ou pule um teste para ficar verde; mudar teste só acompanha
  mudança especificada de comportamento.
- A primeira falha é o resultado: corrija a causa e reexecute a partir da prova de runtime;
  a lei 6 é dona da única exceção de base vermelha.
- Uma edição posterior anula evidência anterior no escopo que toca.
- Cada fronteira (retomada, antes do código, commit, merge) começa do estado vivo: a ponta
  de integração mesclada na lane e a fonte do dono lida; um snapshot, brief ou memória é
  pista, nunca evidência.
- A recusa de um hook é gate falho, nunca burlado (lei 8); done é definido por
  `rules/workflow/agent-delivery-doctrine.md`.
- DONE é obrigatório: nenhum bloqueio — gate vermelho de outro ator ou lock
  dessincronizado, operação longa, falha de ambiente reproduzida — desculpa parar antes;
  remova a causa e termine, parando só pelo que apenas o operador pode conceder (lei 10).
