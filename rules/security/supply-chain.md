---
description: Cooldown de dependências, resolução congelada, containers e entrada de interpretador
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0020] Cadeia de suprimentos

Todo resolvedor, uv incluído, espera um cooldown contínuo de pelo menos sete dias,
definido uma vez na configuração do gerenciador de pacotes dono e do Dependabot como um
intervalo relativo, nunca uma data fixa que expira em silêncio. Os pacotes do próprio
projeto e seus forks são isentos, e um CVE ou correção crítica é isento só por uma
exceção declarada e tipada; locks mudam só como
[comandos canônicos](../workflow/canonical-commands.md) dizem. Estágios finais de container
rodam como usuário não-root dedicado numa base compatível sem achados reproduzíveis de
scanner. Entrada que entra em LDAP, SQL, shell, templates ou qualquer outro interpretador
passa pela validação tipada e primitiva de escape do dono, nunca concatenação de strings.
