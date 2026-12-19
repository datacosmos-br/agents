---
name: mcp-builder
description: "Guia a construção de servidores MCP com FastMCP, ferramentas tipadas e transporte. USE FOR: criar um servidor MCP novo. DO NOT USE FOR: endpoint REST sem pedido de MCP."
license: Apache-2.0
metadata:
  aihub.tags: '["activation:detected","decision:ADR-0038","detect:dependency:npm:@modelcontextprotocol/sdk","detect:dependency:python:fastmcp","effective:2026-09-07","extends:mcp-patterns","route:project","subject:mcp","usage:on-demand"]'
---

Componha com $mcp-patterns: o pai governa a conduta compartilhada; esta skill
acrescenta o procedimento de construção do servidor.

# [S0134] Construção de servidores MCP

Use para construir servidores MCP que permitam a agentes executar tarefas reais
com serviços e APIs externas. Não ative para um endpoint REST sem pedido de MCP.
Avalie a qualidade pela capacidade de concluir essas tarefas com as ferramentas
expostas.

## Proveniência

- Origem: <https://github.com/ComposioHQ/awesome-claude-skills> (`mcp-builder`)
- Commit: `92568c1edaff1bde5371154f036d959346c145a8`
- Licença: Apache-2.0

## Fluxo

1. **Pesquisar e planejar.** Leia [pesquisa e planejamento](references/planning.md)
   antes de escolher operações. Estude o protocolo, o SDK e a API do serviço;
   defina ferramentas, contratos, utilitários e tratamento de erros.
2. **Implementar.** Leia [implementação](references/implementation.md) e o guia da
   linguagem escolhida. Prepare a infraestrutura comum, contratos tipados,
   ferramentas, anotações, paginação e formatos de resposta.
3. **Revisar e validar.** Leia [revisão e validação](references/verification.md).
   Revise qualidade, execute build e testes e aplique o checklist da linguagem.
   Use o harness, tmux ou timeout para não bloquear a sessão com o servidor.
4. **Avaliar o uso.** Leia [avaliações](references/evaluation-workflow.md).
   Crie dez perguntas independentes, realistas, complexas, verificáveis, estáveis
   e somente de leitura; confira as respostas e entregue o XML da avaliação.

## Documentação por fase

Carregue o recurso quando a fase ou a linguagem o exigir. Os detalhes, exemplos,
comandos e checklists permanecem nas referências.

| Quando ler                            | Recurso                                                                                                                     |
| ------------------------------------- | --------------------------------------------------------------------------------------------------------------------------- |
| Pesquisa inicial                      | [Especificação MCP](https://modelcontextprotocol.io/llms-full.txt) e [boas práticas](reference/mcp_best_practices-part1.md) |
| Pesquisa e implementação do SDK       | [URLs oficiais dos SDKs](references/sdk-docs.md)                                                                            |
| Implementação e revisão em Python     | [Guia Python/FastMCP](reference/python_mcp_server-part1.md)                                                                 |
| Implementação e revisão em TypeScript | [Guia Node/TypeScript](reference/node_mcp_server-part1.md)                                                                  |
| Criação e execução da avaliação       | [Guia de avaliação](reference/evaluation-part1.md)                                                                          |

As quatro referências de procedimento preservam o detalhe do guia original em
inglês. A [biblioteca de documentação](references/planning.md#reference-files)
descreve o conteúdo dos guias e quando carregar cada um.
