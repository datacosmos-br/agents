# Procedimento de autoria de skill

## Descoberta

1. Resolva a autoridade de skill ativa a partir da configuração atual do repositório.
2. Pesquise nomes, descrições, procedimentos, política de catálogo e capacidades nativas
   do provedor para o comportamento solicitado.
3. Estenda ou componha o dono existente quando seu contrato já cobre a solicitação.
   Redação semelhante não é uma capacidade distinta.

Para um corpus externo ou histórico, inspecione cada bundle relevante junto com suas
referências, scripts, assets, manifest, proveniência, licença, estado gerado, ativação,
efeitos, consumidores e comportamento de falha. Reduza-o a uma assinatura semântica antes
de comparar nomes. Classifique cada comportamento como já possuído, extensão de um dono,
capacidade recorrente distinta ou resíduo rejeitado. Nunca importe sua estrutura de
diretórios, updater, projeção, runtime ou identidade como alias de compatibilidade.

Conclua a descoberta de catálogo, propriedade, capacidade, caminho e validação antes da
primeira escrita do bundle. Um pré-requisito ausente ou conflitante impede a criação;
nunca crie uma identidade provisória ou fallback local.

## Adjudicação de governança externa

Trate um corpus de governança externo ou histórico como evidência somente leitura, nunca
como um diretório ou identidade a copiar. Leia cada bundle relevante junto com suas
referências, scripts, assets, manifests, proveniência, licença, estado gerado, consumidores,
efeitos executáveis e comportamento de falha. Reduza cada comportamento ao seu resultado,
gatilho, não gatilho, entradas, efeitos, escopo, consumidor e prova material antes de
selecionar um dono.

Classifique cada declaração sobrevivente através do contrato semântico de artefatos deste
repositório: invariantes obrigatórios pertencem a regras, procedimentos condicionais a
skills, gramática de invocação explícita a comandos, e metadados de descoberta a agents ou
config. Apenas o AI Hub mapeia o bundle publicado para o runtime do projeto e a entrega ao
provedor. Estenda ou componha o dono semântico atual quando ele já cobre o comportamento.
Crie uma skill apenas para um resultado recorrente independente com avaliação semântica
completa. Divida fontes mistas e rejeite estrutura copiada, suposições de provedor,
caminhos privados, runtimes estrangeiros, fallback, retry, compatibilidade, execução
parcial e comportamento sem consumidor atual.

Reconecte cada consumidor atual e atualize mapeamento de propriedade, suítes semânticas,
documentação e o bundle público de forma atômica. Remova cada identidade canônica
substituída no mesmo cutover sem modificar o corpus de origem fornecido. Prove o bundle
instalado e zero resíduo de dono duplicado, alias ou consumidor obsoleto; o AI Hub é dono da
geração downstream e de sua prova de ponto fixo.

## Contrato do bundle

Crie um diretório em kebab-case contendo um router compacto `SKILL.md`. Seu frontmatter tem
o nome correspondente e uma descrição em prosa, em português, de 40 a 320 caracteres, numa linha sem
espaços nas pontas, dizendo o que faz e quando usar, conforme ADR-0001. Use `USE FOR:` e,
quando houver limite, `DO NOT USE FOR:`; `Use quando …` e `Use when …` são variantes aceitas. Mantenha
os detalhes de roteamento, não gatilhos, donos invocados e orientação de operação única
no corpo; a descrição não guarda proveniência.

Mantenha ativação, não ativação e roteamento em `SKILL.md`. Coloque procedimento detalhado,
exemplos, schemas ou templates sob os diretórios `references/`, `scripts/` ou `assets/` do
mesmo bundle. Nunca use um symlink, caminho de repositório externo, caminho de home do
usuário ou cópia gerada como fonte de verdade.

## Hierarquia de especialização

Represente especialização com metadados `extends:<skill>` e uma referência explícita de
router `$<parent>`. Componha do amplo ao estreito: capacidade de agent/projeto, tecnologia
ou linguagem, framework ou biblioteca, depois política local do projeto. Um filho contém
apenas o comportamento introduzido em sua camada e delega todo comportamento herdado ao seu
pai. Um pai não contém imports, comandos, tipos, layout ou nomes de framework específicos de
descendentes.

Resolva cada pai a partir do mesmo catálogo físico. Rejeite pais ausentes, auto-arestas,
ciclos, um pai mais especializado que seu filho, regras copiadas redundantes, routers de
compatibilidade e uma relação implícita inferida apenas de um diretório ou palavra-chave.
Uma skill multi-runtime pode declarar vários pais reais; cada aresta precisa de um consumidor
atual e o contrato composto deve permanecer consistente. Atualize a avaliação do filho para
provar seu delta e sua rota ao pai, enquanto a avaliação do pai permanece neutra em
tecnologia.

## Avaliação

Toda skill ativa é dona de um manifest `suite.yaml` neutro em provedor com exatamente três
papéis semânticos:

- um caminho feliz realista usando um fixture regular específico do domínio;
- uma entrada genuinamente ausente ou ambígua que falha fechado;
- uma solicitação adjacente única que não deve disparar a skill.

Use asserções materiais de artefato ou resultado, um grader de prompt específico da skill e
uma duração de comportamento estritamente abaixo do timeout do executor. IDs de tarefa e
prompts são globalmente únicos. Um fixture genérico, prompt de frontmatter copiado, caso
“vazio” não vazio ou `task_completed` sem prova é inválido.

Crie ou atualize o router, os recursos de suporte e todos os três papéis de avaliação
semântica como uma única mudança atômica de bundle. Não publique um router com avaliações
parciais.

## Validação

Prove o bundle instalado através de `make runtime` e use os gates de entrega em
`rules/workflow/canonical-commands.md`. O dono do check executa o verificador oficial de
spec do Waza sobre cada par skill/avaliação projetado offline no limite exato. Corrija
achados de orientação e aviso em sua fonte. O AI Hub é dono da execução de modelo ao vivo.
Se a skill altera o contrato semântico público, migre todos os consumidores do AI Hub no
mesmo cutover;
o AI Hub é dono da geração downstream.

Antes de adicionar, remover ou renomear uma skill, pesquise mapas de migração, listas de
categoria, critérios de aceitação numéricos, fixtures, docs, inventários gerados e
contratos de CI. Atualize cada dono de contagem atual de forma atômica com o bundle e o
lock, preservando a saída histórica de comandos como história. Uma contagem de catálogo que
difere de um contrato de aceitação ativo é um defeito bloqueante, não uma adição externa ou
acompanhamento de documentação.

A primeira falha causal de gate interrompe essa invocação de validação. Corrija o dono do
bundle e reexecute cada gate invalidado antes de publicar; nunca repita um comando
inalterado, substitua um gate, publique evidência parcial ou entregue um scaffold com
falha. Exija zero resíduo de identidade duplicada, router de compatibilidade, placeholder e
consumidor substituído.

## Limites

- Uma classe de comportamento estrita por skill; sem duplicata, alias, router de
  compatibilidade ou identidade importada.
- Skills genéricas de projeto não contêm fluxo de trabalho privado, tracker, caminho de
  home ou contrato entre repositórios.
- Skills de tecnologia são distribuídas apenas após detecção estruturada de projeto e
  nunca como capacidades pessoais.
- Skills pessoais contêm fluxos de trabalho e capacidades do operador não tecnológicos.
- Invariantes obrigatórios, gramática de invocação explícita e metadados de descoberta
  permanecem com regras, comandos, agents e config. Runtime e entrega ao provedor
  permanecem fora deste bundle, com o AI Hub; divida uma fonte histórica mista em vez de
  copiar essas declarações aqui.
