# Procedimento do Video Editing

## Video Editing

Ative para cortar, montar, processar ou entregar edições a partir de gravações
de origem existentes. Não
ative para geração de vídeo apenas por prompt.

### Preflight

Antes de criar um proxy, segmento, transcrição ou saída, carregue e valide:

- cada caminho exato de origem, stream, duração, taxa de quadros e direito de uso;
- a lista completa de decisões de edição, a ordenação e os assets criativos solicitados;
- container de saída, codecs, resolução, taxa de quadros, loudness, destino e política
  de sobrescrita;
- a única toolchain de edição selecionada pelo operador ou pelo projeto e suas versões;
- staging no sistema de arquivos de destino, capacidade, publicação, limpeza e
  responsabilidade de recuperação;
- todo valor de ambiente não derivável realmente exigido por um serviço externo
  selecionado explicitamente. Padrões calculados pelo dono não exigem entrada do consumidor.

Entrada ausente, vazia, conflitante, ilegível ou não expandida para no primeiro defeito
com zero efeitos em mídia ou sistema de arquivos. Credenciais vêm apenas do
ambiente de processo
atual validado; keyring, secret-tool, perfis, aliases e segredos embutidos são
proibidos.

### Contrato de edição

1. Preserve a mídia de origem byte a byte e escreva apenas nos caminhos de staging e
   destino aprovados.
2. Converta a lista de decisões validada em operações determinísticas para a toolchain
   selecionada. Não adicione cortes, legendas, gravações geradas, música, voz, reenquadramento,
   provider ou modelo que o operador não solicitou.
3. Execute processos filhos de forma causal. O primeiro código de saída
   diferente de zero, timeout, sinal ou
   saída incompleta interrompe a edição com sua falha original; nunca capture e continue,
   tente novamente, troque o encoder, mude de provider/modelo ou finalize manualmente.
4. Verifique a ordem exata de segmentos, duração, streams, codecs, resolução,
   taxa de quadros, loudness e conteúdo solicitado do artefato em staging antes da publicação.
5. Publique o artefato verificado completo de forma atômica. Uma verificação ou
   publicação falha não deixa artefato no destino nem resíduo de proxy,
   segmento, transcrição, lista
   ou render parcial.

A limpeza pode capturar apenas para anexar uma falha secundária de limpeza
enquanto relança a
causa original. Relate o artefato material, a origem preservada, a evidência exata de verificação,
e o resultado de zero resíduo. Não ofereça um entregável alternativo ou reduzido.
