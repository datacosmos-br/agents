# Inicialização e empacotamento

Consulte antes de executar os scripts e ao preparar uma exportação ZIP. Os exemplos
partem do diretório desta skill; use o Python do ambiente selecionado pelo projeto.

### Step 3: Initializing the Skill

At this point, it is time to actually create the skill.

Skip this step only if the skill being developed already exists, and iteration or
packaging is needed. In this case, continue to the next step.

When creating a new skill from scratch, always run the `init_skill.py` script. The
script conveniently generates a new template skill directory that automatically includes
everything a skill requires, making the skill creation process much more efficient and
reliable.

Usage:

```bash
scripts/init_skill.py <skill-name> --path <output-directory>
```

The script:

- Creates the skill directory at the specified path
- Generates a SKILL.md template with proper frontmatter and TODO placeholders
- Creates example resource directories: `scripts/`, `references/`, and `assets/`
- Adds example files in each directory that can be customized or deleted

After initialization, customize or remove the generated SKILL.md and example files as
needed.

### Step 5: Packaging a Skill

When a distributable ZIP is requested, package the ready skill after the canonical
bundle gates pass. ZIP export does not replace publication by the catalog consumer.
The packaging script runs quick validation before creating the archive:

```bash
scripts/package_skill.py <path/to/skill-folder>
```

Optional output directory specification:

```bash
scripts/package_skill.py <path/to/skill-folder> ./dist
```

The packaging script will:

1. **Validate** the skill automatically, checking:
   - YAML frontmatter format and required fields
   - Skill naming conventions
   - The description checks implemented by `quick_validate.py`

   The catalog gates own directory, resource-reference and full bundle validation;
   the packaging script is not a second implementation of those gates.

2. **Package** the skill if validation passes, creating a zip file named after the skill
   (e.g., `my-skill.zip`) that includes all files and maintains the proper directory
   structure for distribution.

If validation fails, the script exits with code 1 without creating a package.
The packaging CLI does not print the reason. Check the requirements above, correct
the metadata, and package again.

