# Inicialização e empacotamento

Use o Python provisionado por `make setup` e a versão correspondente de
`agents-governance`. Os exemplos partem do diretório desta skill.

## Inicialização

Somente para uma skill nova, escolha o nome em kebab-case e o diretório pai aprovado.
O inicializador reutiliza o diretório pai. Se o diretório da skill já existir,
a CLI encerra com código 1 sem alterar seu conteúdo.

```bash
ai-hub run -- scripts/init_skill.py <skill-name> --path <output-directory>
```

O script gera um rascunho de `SKILL.md` e exemplos em `scripts/`, `references/` e
`assets/`. Preencha a descrição e os metadados reais do catálogo. Adapte instruções,
ligue os recursos úteis e remova os exemplos gerados sem uso. Complete as avaliações
antes de apresentar a skill como pronta.

## Validação e exportação

```bash
ai-hub run -- scripts/quick_validate.py <path/to/skill-folder>
```

A checagem rápida usa o leitor YAML do catálogo para conferir nome, diretório e
estrutura da descrição. Revise o idioma do texto separadamente. Um marcador em inglês
pode introduzir conteúdo em português. A criação, a validação e a exportação recusam
links simbólicos também nos diretórios ancestrais dos caminhos informados.
Aplique os gates completos de `$skill-governance` para validar tags, hierarquia,
arquivos, referências, avaliações e orçamentos.

Só exporte um ZIP se solicitado. Escolha a saída fora do diretório da skill.
Sem o segundo argumento o destino é o diretório de trabalho atual.

```bash
ai-hub run -- scripts/package_skill.py <path/to/skill-folder> ./dist
```

O empacotador confere os metadados antes de gravar `<skill-name>.zip`. Mantém a
estrutura da skill, exclui caches de bytecode e recusa links simbólicos no pacote ou no
arquivo de saída. Só substitui o ZIP após a escrita completa. Se a validação recusar o
rascunho, a CLI retorna código 1 e indica o motivo sem criar o arquivo. Corrija a causa
antes de tentar de novo. A publicação continua com o consumidor do catálogo.
