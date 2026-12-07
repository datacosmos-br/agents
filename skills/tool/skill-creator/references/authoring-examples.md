# Exemplos de descoberta e autoria

Consulte para levantar casos concretos, planejar recursos e editar instruções.

## Sumário

- [Entender os casos](#step-1-understanding-the-skill-with-concrete-examples)
- [Planejar recursos](#step-2-planning-the-reusable-skill-contents)
- [Editar a skill](#step-4-edit-the-skill)
- [Iterar](#step-6-iterate)

### Step 1: Understanding the Skill with Concrete Examples

Skip this step only when the skill's usage patterns are already clearly understood. It
remains valuable even when working with an existing skill.

To create an effective skill, clearly understand concrete examples of how the skill will
be used. This understanding can come from either direct user examples or generated
examples that are validated with user feedback.

For example, when building an image-editor skill, relevant questions include:

- "What functionality should the image-editor skill support? Editing, rotating, anything
  else?"
- "Can you give some examples of how this skill would be used?"
- "I can imagine users asking for things like 'Remove the red-eye from this image' or
  'Rotate this image'. Are there other ways you imagine this skill being used?"
- "What would a user say that should trigger this skill?"

To avoid overwhelming users, avoid asking too many questions in a single message. Start
with the most important questions and follow up as needed for better effectiveness.

Conclude this step when there is a clear sense of the functionality the skill should
support.

### Step 2: Planning the Reusable Skill Contents

To turn concrete examples into an effective skill, analyze each example by:

1. Considering how to execute on the example from scratch
2. Identifying what scripts, references, and assets would be helpful when executing
   these workflows repeatedly

Example: When building a `pdf-editor` skill to handle queries like "Help me rotate this
PDF," the analysis shows:

1. Rotating a PDF requires re-writing the same code each time
2. A `scripts/rotate_pdf.py` script would be helpful to store in the skill

Example: When designing a `frontend-webapp-builder` skill for queries like "Build me a
todo app" or "Build me a dashboard to track my steps," the analysis shows:

1. Writing a frontend webapp requires the same boilerplate HTML/React each time
2. An `assets/hello-world/` template containing the boilerplate HTML/React project files
   would be helpful to store in the skill

Example: When building a `big-query` skill to handle queries like "How many users have
logged in today?" the analysis shows:

1. Querying BigQuery requires re-discovering the table schemas and relationships each
   time
2. A `references/schema.md` file documenting the table schemas would be helpful to store
   in the skill

To establish the skill's contents, analyze each concrete example to create a list of the
reusable resources to include: scripts, references, and assets.

### Step 4: Edit the Skill

When editing the (newly-generated or existing) skill, remember that the skill is being
created for another agent instance to use. Focus on including information that would be
beneficial and non-obvious to the agent. Consider what procedural knowledge,
domain-specific details, or reusable assets would help another agent instance execute
these tasks more effectively.

#### Start with Reusable Skill Contents

To begin implementation, start with the reusable resources identified above: `scripts/`,
`references/`, and `assets/` files. Note that this step may require user input. For
example, when implementing a `brand-guidelines` skill, the user may need to provide
brand assets or templates to store in `assets/`, or documentation to store in
`references/`.

Also, delete any example files and directories not needed for the skill. The
initialization script creates example files in `scripts/`, `references/`, and `assets/`
to demonstrate structure, but most skills won't need all of them.

#### Update SKILL.md

**Writing Style:** Write the entire skill using **imperative/infinitive form**
(verb-first instructions), not second person. Use objective, instructional language
(e.g., "To accomplish X, do Y" rather than "You should do X" or "If you need to do X").
This maintains consistency and clarity for AI consumption.

To complete SKILL.md, answer the following questions:

1. What is the purpose of the skill, in a few sentences?
2. When should the skill be used?
3. In practice, how should the agent use the skill? All reusable skill contents
   developed above should be referenced so that the agent knows how to use them.

### Step 6: Iterate

After testing the skill, users may request improvements. Often this happens right after
using the skill, with fresh context of how the skill performed.

**Iteration workflow:**

1. Use the skill on real tasks
2. Notice struggles or inefficiencies
3. Identify how SKILL.md or bundled resources should be updated
4. Implement changes and test again
