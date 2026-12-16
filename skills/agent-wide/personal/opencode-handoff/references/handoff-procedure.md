# Handoff de Sessão OpenCode — Procedimento

Um registro de sessão OpenCode é evidência de execução, não autoridade para repetir
ações obsoletas.

## Preflight

1. Resolva se o operador autorizou apenas inspeção, replanejar-e-pausar ou
   execução continuada. Acesso à sessão não implica permissão de execução.
2. Leia as instruções atuais do repositório de destino e resolva seus donos de tracker,
   Git, projeção e runtime antes de efeitos.
3. Confirme que a sessão existe. Registre seu id, diretório, título, agente, modelo,
   horário de atualização e tamanho em tokens.

## Exportação e leitura

Execute o exportador determinístico da skill. Ele invoca primeiro a exportação nativa e
preserva seu código de saída e diagnósticos antes de ler o banco de dados:

```bash
ai-hub run -- python scripts/export_session_snapshot.py <session-id>
```

Plugins podem imprimir avisos contendo JSON antes do documento da sessão. Não presuma
que o primeiro `{` inicia a exportação, e nunca descarte um erro de provider ou de credencial apenas
para fazer o parsing ter sucesso.

O script resolve o dono de dados do OpenCode com `opencode debug paths`, grava stdout e stderr nativos
diretamente em arquivos privados, valida o documento nativo completo e
mantém um resultado inválido com um nome `.invalid` explícito. Ele abre o
`opencode.db` reportado por meio da URI SQLite `mode=ro`, habilita `query_only`, valida uma
allowlist estrita de tabelas/colunas e exporta o JSON completo de mensagens e partes da sessão exata,
incluindo texto, raciocínio, entrada de ferramenta, saída de ferramenta e erro de ferramenta. Ele lê o
schema V2 (`session_v2`, `session_message`, `session_part`, ordenado por `seq` e `ordinal`) quando
ele é dono da sessão; as mensagens presentes só no V2 e só no legado são unidas por id com a ordem
cronológica restaurada, e se o V2 não tiver partes para aquela sessão e o legado tiver, as partes vêm
do schema legado (`session`, `message`, `part`) em vez de se perderem. Sem nenhum dos dois, o
diretório de evidência é publicado com a exportação nativa preservada e o erro do banco registrado no
manifesto, saindo diferente de zero. O diretório é
publicado atomicamente abaixo do caminho `exports/<session-id>/` do dono de dados do OpenCode com
modo `0700`; todo arquivo tem modo `0600` e toda origem tem um digest SHA-256 em
`manifest.json`.

O snapshot do banco de dados e os logs nativos são privados e podem conter saída bruta de ferramentas. Apenas
`handoff.sanitised.md` oculta chaves de segredo e texto com formato de credencial para revisão do operador.
Uma exportação nativa com falha ou inválida torna o comando diferente de zero após a publicação do diretório de evidência;
o sucesso do banco de dados nunca altera esse status nativo.

Para uma sessão grande, leia apenas o handoff sanitizado gerado e consulte o snapshot
privado localmente para ids de mensagem exatos adicionais. Nunca imprima o snapshot
bruto, consulte tabelas de credenciais ou exponha segredos de ambiente.

## Reconstruir e cruzar verificações

Recupere um cursor contendo:

- objetivo original e a correção mais recente do operador;
- plano persistido e primeiro passo inacabado;
- últimos comandos bem-sucedidos e com falha, cwd, status de saída e saída decisiva;
- repositórios e caminhos alterados;
- estado do tracker e dependências;
- branch, HEAD, mudanças na worktree e estado de integração;
- evidência de runtime atual relevante para o passo inacabado;
- gates invalidados por edições, commits mais novos ou deriva de runtime.

Cruze cada alegação de continuação com registros de estado registrados, histórico Git,
realidade medida e intenção atual do código integrado. Corrija suposições obsoletas da
sessão no plano proposto; nunca mude a realidade para preservar uma transcrição
obsoleta.

## Transferir para o Codex

O Codex é dono da execução após a reconstrução. Não retome o OpenCode apenas para
transferir a propriedade, copiar patches da transcrição, trocar um modelo ou provider
que falhou ou repetir descobertas cuja evidência continua atual.

Quando a aprovação foi solicitada antes da continuação, pare após apresentar o que está
comprovadamente completo, o que permanece inválido ou inacabado, as mudanças de
propriedade já presentes, o plano ordenado corrigido, os gates invalidados e o próximo
comando exato. Caso contrário, comece apenas no primeiro passo inacabado após a
verificação cruzada passar.

## Contrato de falha e saída

- Uma exportação com falha permanece com falha mesmo que a inspeção do banco de dados
  tenha sucesso; relate ambos os fatos.
- Uma credencial selecionada inválida interrompe aquela invocação sem substituição de
  provider/modelo.
- Saída de comando desconhecida, status de saída, propriedade de arquivo sujo ou dono de
  branch são um fato não resolvido a provar antes de qualquer mutação.
- Itens de todo não provam conclusão. Gates atuais, landing, prova em runtime e
  fechamento do tracker provam.

Relate o id da sessão, o cursor recuperado, divergências, evidência exata com cwd e
código de saída, passos replanejados e o status: aguardando aprovação, ativo ou
bloqueado.
