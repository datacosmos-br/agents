# Inicialização e empacotamento

Consulte antes de executar os scripts e ao preparar uma exportação ZIP. Os exemplos
partem do diretório desta skill; use o Python do ambiente selecionado pelo projeto.

### Etapa 3: Inicializar a skill

Nesta etapa, crie a skill.

Pule esta etapa apenas se a skill já existir e precisar de iteração ou empacotamento.
Nesse caso, siga para a próxima etapa.

Ao criar uma skill do zero, execute sempre o script `init_skill.py`. Ele gera um
diretório de modelo com todos os elementos necessários à skill, tornando sua criação
mais eficiente e confiável.

Uso:

```bash
scripts/init_skill.py <skill-name> --path <output-directory>
```

O script:

- Cria o diretório da skill no caminho especificado
- Gera um modelo de SKILL.md com frontmatter adequado e placeholders TODO
- Cria diretórios de recursos de exemplo: `scripts/`, `references/` e `assets/`
- Adiciona arquivos de exemplo em cada diretório, que podem ser personalizados ou
  excluídos

Após a inicialização, personalize ou remova o SKILL.md e os arquivos de exemplo gerados,
conforme a necessidade.

### Etapa 5: Empacotar uma skill

Quando houver pedido de um ZIP para distribuição, empacote a skill pronta após a
aprovação nos gates canônicos do bundle. A exportação ZIP não substitui a publicação
pelo consumidor do catálogo. O script de empacotamento executa a validação rápida
antes de criar o arquivo:

```bash
scripts/package_skill.py <path/to/skill-folder>
```

Diretório de saída opcional:

```bash
scripts/package_skill.py <path/to/skill-folder> ./dist
```

O script de empacotamento:

1. **Valida** a skill automaticamente, verificando:
   - Formato do frontmatter YAML e campos obrigatórios
   - Convenções de nome da skill
   - Checagens de description implementadas por `quick_validate.py`

   Os gates do catálogo validam o diretório, as referências a recursos e o bundle
   completo; o script de empacotamento não reimplementa esses gates.

2. **Empacota** a skill se a validação passar, criando um arquivo ZIP com o nome da
   skill, como `my-skill.zip`, que inclui todos os arquivos e mantém a estrutura de
   diretórios adequada à distribuição.

Se a validação falhar, o script encerra com código 1 sem criar o pacote.
A CLI do empacotador não imprime o motivo. Confira os requisitos acima, corrija os
metadados e empacote novamente.

