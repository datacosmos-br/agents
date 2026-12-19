---
globs: ["*.py", "**/*.py", "pyproject.toml"]
description: Fatos de Python que seus linters não impõem
metadata:
  aihub.tags: '["decision:ADR-0038","effective:2026-11-03","route:both"]'
---

# [R0012] Python

Em projetos internos, Rope é dono da semântica Python, refatorações e edições de import,
e uma regra do codemod nativo autoral com seu fix reescreve apenas um padrão sintático
simples; nenhuma outra ferramenta reescreve semântica Python. Um fork segue as
ferramentas do seu upstream; em todo outro projeto, internos inclusive, Ruff é dono de
formatação e lint e Pyrefly é dono da análise de tipos de programa inteiro, ambos
chamados da linha de comando pelo verbo de gate do próprio projeto sob a configuração do
próprio projeto, e nenhum segundo formatador, linter ou verificador de tipo roda ao lado
deles. Os donos declarados de ambiente e lock de cada projeto se aplicam. Um dono de
configuração tipado por projeto parseia arquivos, ambiente e argumentos uma vez e
entrega valores tipados congelados aos consumidores. Entrada Pydantic é parseada uma vez
na fronteira com `model_validate` ou `model_validate_json` e viaja para dentro como o
modelo. Modelos compõem por herança e composição, cada campo declarado uma vez no seu
dono (skill `data-modeling`). Pacotes, módulos e diretórios são nomeados por
responsabilidade na forma PEP 8, nunca por número, fragmento ou biblioteca. Num projeto
construído sobre facades FLEXT (`c`, `t`, `p`, `m`, `u`), o pacote privado de uma facade
é `_<facade>/`, nunca um nome `_part`/`_parts`; a facade o compõe por MRO através de
imports, expõe só métodos públicos, e consumidores e testes usam só a facade. O cache de
bytecode fica ligado, e importar um módulo não tem efeitos colaterais; o resto é a
[lei](law.md).
