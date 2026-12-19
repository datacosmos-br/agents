---
name: skill-share
description: "Prepara ou distribui uma skill para um destinatário. USE FOR: compartilhar com uma pessoa, equipe, canal ou outro ambiente. DO NOT USE FOR: só criar, editar, validar ou gerar um ZIP local, nem para documentos comuns."
license: unlicensed (attributed)
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-09-07","usage:on-demand"]'
---

# [S0047] Compartilhar uma skill

1. Identifique a versão, o destinatário, o ambiente e o conteúdo autorizado. Distinga
   preparar para distribuição, anunciar um link e enviar um arquivo. Só envie quando o
   pedido atual autorizar o envio ao destino identificado. Se faltar o destino ou a
   autorização, mantenha a preparação local e indique o que falta.
2. Para criar ou revisar antes da distribuição, componha com `$skill-creator` e
   `$skill-governance` no catálogo ativo. Confirme nome, descrição, estrutura,
   referências, scripts, assets e avaliações da versão aprovada. Use o empacotador
   desse fluxo quando o pedido incluir ZIP. Inspecione o inventário e interrompa o
   envio diante de segredos, dados privados, caminhos externos ou arquivos inesperados.
3. Verifique acesso de leitura à origem e, para criar arquivos, escrita no destino
   local. Confira se o destinatário pode acessar o link sem ampliar permissões.
   Use a conexão autorizada do ambiente. Se faltar acesso, informe o bloqueio sem
   expor credenciais, mudar de conta ou tentar outro canal.
4. No Slack via Rube, resolva o canal no workspace correto com `SLACK_FIND_CHANNELS`.
   Para o anúncio autorizado, escolha `SLACK_SEND_MESSAGE` ou
   `SLACK_POST_MESSAGE_WITH_BLOCKS`. Inclua nome, finalidade, versão e link aprovado.
   Use a operação própria de arquivo quando for solicitado um anexo. Um anúncio
   automático só cabe no fluxo de equipe que já autoriza esse destino e conteúdo.
5. Informe separadamente o que foi preparado e o que o canal confirmou, com versão,
   destino e recibo. Sem confirmação, consulte o histórico autorizado antes de
   reenviar. Uma mensagem sobre um ZIP não comprova o upload.

## Proveniência

- Origem: <https://github.com/ComposioHQ/awesome-claude-skills> (`skill-share`)
- Commit: `92568c1edaff1bde5371154f036d959346c145a8`
- Licença: unlicensed (attributed)
