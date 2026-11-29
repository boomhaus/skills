# Feature Design Template

The file `create-feature` writes to `plan/NNN-name/design.md`. `/boom-product:create-plan` reads it as its source, so every section is written for a reader who was not in the conversation. A section with nothing to say gets one line saying so.

```markdown
# <Feature name>: Design

## Need

<Who has the problem, what they cannot do today, and how they will know it is solved.>

## Approach

<The chosen option in a short paragraph.>

**Considered and not chosen**

| Option | Why not |
|---|---|
| <option> | <the reason that decided it> |

## Fit

- **PRD:** <inside scope / touches the non-goal "<text>" and the user chose to proceed
  because ...> ([PRD](../../docs/PRD.md#scope))
- **Depends on decisions:** <IDs, each with a few words>
- **Overturns decisions:** <IDs, or "none">

## What exists today

- `<path>` - <what it does and how this feature uses or extends it>
- Closest existing feature: <name, path, and how the new one differs>
- Conventions to follow: <how comparable features are structured and tested here>

## Behaviour

<What a user or caller can do and what the system does in response, in the present tense,
including the designed unhappy paths.>

## Public contract changes

<Each new or changed route, entity, field, or screen, complete, in the form the project's
docs use. "None" when the feature changes no public contract.>

## Where it lives

| Module or path | New or existing | Role in this feature |
|---|---|---|
| `<path>` | existing | <what is added or changed> |

## New decisions

| ID | Status | Decision | Why | Rejected | Revisit when |
|---|---|---|---|---|---|
| <next free ID> | proposed | ... | ... | ... | ... |

<Include a superseding row for each overturned decision.>

## Docs to update

<From boom-product:update-docs in report-only mode. Each entry: file, the quoted line, and what it must
say once the feature lands.>

- `docs/<file>.md:<line>` - "<quoted line>"
  <what changes>

<Or: "No docs folder" / "No affected passages found (N files read)".>

## Open questions

<Each with what it blocks. "None" if none.>
```

Notes:

- **Public contract changes** are written so they can be moved into the docs unchanged. Use the templates the project's existing docs follow for a route or an entity.
- **Where it lives** names modules, not functions. Signatures and shared types are designed by `/boom-product:create-plan`.
- **New decisions** take the next free IDs after the last row of `docs/decisions.md`. They are `proposed` in this file; the step that puts a decision into effect appends its row to `docs/decisions.md` as `accepted`.
