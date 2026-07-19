# Contributing a Skill

Every skill lives in its own folder under [`skills/`](skills/) and is a valid [Agent Skill](https://docs.claude.com/en/docs/agents-and-tools/agent-skills/overview).

## Anatomy of a skill

```
skills/<skill-name>/
├── SKILL.md          ← required: frontmatter + instructions
├── references/       ← optional: checklists, rubrics, data the skill reads
├── scripts/          ← optional: helper scripts the skill runs
└── assets/           ← optional: templates, images
```

### `SKILL.md` frontmatter (required)

```yaml
---
name: skill-name-in-kebab-case
description: What the skill does AND when to use it. Lead with the trigger.
---
```

- `name` — kebab-case, must match the folder name.
- `description` — this is what the model reads to decide whether to activate the skill. Be specific about the trigger, inputs, and outputs. This is the single most important line in the file.

Keep `SKILL.md` focused; push long checklists, rubrics, and data into `references/` and point to them from the workflow.

## Steps to add a skill

1. Copy [`skills/_template/`](skills/_template/) to `skills/<your-skill-name>/`.
2. Fill in the frontmatter and body.
3. Add supporting material under `references/` if needed.
4. Add a row to the **Skills catalog** table in [`README.md`](README.md) and bump the `skills-N` badge.
5. Open a PR. The `validate-skills` workflow checks that every `SKILL.md` has valid `name` + `description` frontmatter and that the folder name matches `name`.

## Conventions

- Folder and `name` in kebab-case, matching.
- One capability per skill — if it's doing two jobs, split it.
- Defensive / authorized-use framing. Include guardrails and note where human judgment is required.
- Defang indicators (`hxxp://`, `1.2.3[.]4`) in any example or output involving live IOCs.
