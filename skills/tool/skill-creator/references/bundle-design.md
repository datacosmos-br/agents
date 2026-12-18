# Desenho do bundle

Consulte ao decidir entre instruções, scripts, referências e assets. O conteúdo de
referência preserva os conceitos e exemplos da fonte declarada no SKILL.md.

## Sumário

- [Capacidades](#capacidades)
- [Anatomia e recursos](#anatomia-de-uma-skill)
- [Divulgação progressiva](#princípio-de-divulgação-progressiva)

## Sobre skills

Skills são pacotes modulares e autocontidos que ampliam as capacidades do agente com
conhecimentos especializados, fluxos de trabalho e ferramentas. Pense nelas como
"guias de integração" para domínios ou tarefas específicos: transformam um agente de
propósito geral em um agente especializado, equipado com conhecimento procedural que
nenhum modelo consegue possuir por completo.

### Capacidades

1. Fluxos especializados - Procedimentos com várias etapas para domínios específicos
2. Integrações com ferramentas - Instruções para formatos de arquivo ou APIs específicos
3. Conhecimento de domínio - Conhecimentos, schemas e lógica de negócio da empresa
4. Recursos incluídos - Scripts, referências e assets para tarefas complexas e
   repetitivas

### Anatomia de uma skill

Toda skill contém um arquivo SKILL.md obrigatório e pode incluir recursos opcionais:

```text
skill-name/
├── SKILL.md (required)
│   ├── YAML frontmatter metadata (required)
│   │   ├── name: (required)
│   │   └── description: (required)
│   └── Markdown instructions (required)
└── Bundled Resources (optional)
    ├── scripts/          - Executable code (Python/Bash/etc.)
    ├── references/       - Documentation intended to be loaded into context as needed
    └── assets/           - Files used in output (templates, icons, fonts, etc.)
```

#### SKILL.md (obrigatório)

**Qualidade dos metadados:** `name` e `description` no frontmatter YAML determinam
quando o agente usará a skill. Especifique o que a skill faz e quando utilizá-la.
Aplique o contrato vigente de description, definido por $skill-governance e pelo
catálogo. Não imponha aqui um segundo contrato de estilo para o frontmatter.

#### Recursos incluídos (opcionais)

##### Scripts (`scripts/`)

Código executável (Python/Bash/etc.) para tarefas que exigem comportamento confiável e
determinístico ou cujo código é reescrito repetidamente.

- **Quando incluir**: Quando o mesmo código é reescrito repetidamente ou quando é
  necessário garantir comportamento determinístico
- **Exemplo**: `scripts/rotate_pdf.py` para tarefas de rotação de PDF
- **Benefícios**: Economizam tokens, são determinísticos e podem ser executados sem
  carregar seu conteúdo no contexto
- **Observação**: O agente ainda pode precisar ler os scripts para corrigi-los ou
  adaptá-los ao ambiente

##### Referências (`references/`)

Documentação e material de referência carregados no contexto conforme a necessidade
para orientar o processo e o raciocínio do agente.

- **Quando incluir**: Para documentação que o agente deve consultar durante o trabalho
- **Exemplos**: `references/finance.md` para schemas financeiros, `references/mnda.md`
  para um modelo de NDA da empresa, `references/policies.md` para políticas da empresa
  e `references/api_docs.md` para especificações de API
- **Casos de uso**: Schemas de banco de dados, documentação de API, conhecimento de
  domínio, políticas da empresa e guias detalhados de fluxo de trabalho
- **Benefícios**: Mantêm o SKILL.md enxuto; são carregadas apenas quando o agente
  identifica a necessidade
- **Boa prática**: Se os arquivos forem grandes (>10 mil palavras), inclua no SKILL.md
  padrões de busca com grep
- **Evite duplicação**: Cada informação deve ficar no SKILL.md ou nos arquivos de
  referência, nunca nos dois. Prefira referências para informações detalhadas, a menos
  que sejam essenciais à skill. Isso mantém o SKILL.md enxuto e a informação acessível,
  sem ocupar desnecessariamente a janela de contexto. Mantenha no SKILL.md apenas as
  instruções procedurais essenciais e a orientação do fluxo de trabalho; mova material
  de consulta detalhado, schemas e exemplos para os arquivos de referência.

##### Assets (`assets/`)

Arquivos usados nos artefatos produzidos pelo agente, sem a intenção de carregar seu
conteúdo no contexto.

- **Quando incluir**: Quando a skill precisa de arquivos que serão usados no resultado
  final
- **Exemplos**: `assets/logo.png` para recursos da marca, `assets/slides.pptx` para
  modelos de PowerPoint, `assets/frontend-template/` para uma estrutura inicial
  HTML/React e `assets/font.ttf` para tipografia
- **Casos de uso**: Modelos, imagens, ícones, código inicial, fontes e documentos de
  exemplo que serão copiados ou modificados
- **Benefícios**: Separam os recursos de saída da documentação e permitem usar arquivos
  sem carregar seu conteúdo no contexto

### Princípio de divulgação progressiva

As skills usam três níveis de carregamento para gerenciar o contexto com eficiência:

1. **Metadados (name + description)** - Sempre no contexto (~100 palavras)
2. **Corpo do SKILL.md** - Quando a skill é acionada (<5k palavras)
3. **Recursos incluídos** - Conforme a necessidade do agente (sem limite*)

*Sem limite porque os scripts podem ser executados sem leitura na janela de contexto.
