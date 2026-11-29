# Doc Templates

Templates for the files `create-docs` writes. Keep the headings and their order so readers and `/boom-product:update-docs` find the same thing in the same place across projects. Drop a section that has nothing to say.

Conventions for every doc:

- Present tense, describing the system as designed.
- Cite a decision by ID in parentheses where a rule rests on it: `(D014)`.
- Link to the heading that owns a fact instead of repeating it.
- Mark a value the user has not confirmed with `(proposed)` directly after it.
- Mark something that is designed but not part of the current version with `(not in <version>)` at its heading, so nobody reads it as built.

## `PRD.md`

About one page. No mechanisms, limits, or status codes.

```markdown
# PRD: <Product>

## What it is

<Two short paragraphs: the one job it does, and the shape it takes (service, app, CLI).
One line of tech.>

## Who it's for

<The user or the calling system, concretely, and what they are doing when they use it.>

## How it is used

1. **<Step of the core loop>.** <One or two sentences.>
2. ...

## Principles

- **<Principle>.** <What it means in practice.>

## Scope

### In <version>
- <capability>

### Not in <version>
<Non-goals, each with a few words on why or where it lives instead.>

## Success

- <Observable criterion that is plainly met or not met.>

## Surface

<A short map of what exists: the screens, or the route groups, each one line and a link
to its doc.>

## Open questions

<Each with what it blocks. Omit the section when there are none.>
```

## `decisions.md`

One table, one row per decision, append-only.

```markdown
# Decisions

What was decided and why, so a choice made for a reason is not reversed by accident.
To challenge a decision, add a new row that supersedes it; rows are never edited or removed,
apart from the Status cell of the row being superseded.

| ID | Date | Status | Decision | Why | Rejected | Revisit when |
|---|---|---|---|---|---|---|
| D001 | 2026-11-20 | accepted | The consumer chooses the job ID. | Resubmitting after a crash is then harmless. | Server-assigned IDs | A consumer cannot generate unique IDs |
| D002 | 2026-11-20 | superseded by D007 | A tenant has up to two keys. | Allows rotation. | One key | - |
```

Rules:

- IDs are `D001`, `D002`, ... in the order decided, never reused.
- Status is `accepted`, `proposed` (not yet confirmed by the user), or `superseded by D0NN`.
- One sentence per cell. When the spec's own wording runs long, the cell keeps the decision in one sentence and the rest moves to the topic doc the decision shapes; the Why cell links to that heading.
- A decision the spec records as replacing an earlier one becomes two rows: the earlier one `superseded by` the later.
- `Rejected` names the alternative considered, or `-` when none was.
- `Revisit when` is a condition someone could observe, or `-`.
- Date is when it was decided, taken from the spec; when the spec gives none, the date the doc was written.
- A literal pipe inside a cell is written `\|`.

## `data-model.md`

```markdown
# Data model

<One paragraph: where the data lives and the rules every record follows (IDs, timestamps,
units, tenancy).>

## <Entity>

**Purpose:** <why it exists, in one sentence.>

| Field | Type | Required | Note |
|---|---|---|---|
| id | string | yes | <format, who assigns it> |

**Lifecycle:** <how a record is created, what changes it, when and how it is removed.>

**Relationships:** <which entities it refers to and is referred to by, and what happens
to it when they go.>

**Invariants:**
- <A statement that must always be true of this entity (cite the decision).>
```

The field table is the design until the schema exists in code, and after that it is the passage most likely to go stale. Keep the Note column for what the type cannot say: units, ranges, who writes the field, why it exists.

## `api/<route-group>.md`

```markdown
# <Route group>

<One paragraph: what a caller uses these routes for.>

**Auth:** <how a caller is identified, or a link to the heading that says so.>

## <METHOD> <path>

<What it does, in one or two sentences.>

**Request**

| Part | Name | Type | Required | Note |
|---|---|---|---|---|
| path | jobId | string | yes | 32 to 64 lowercase hex characters |
| body | input | object | yes | The job type's input |

**Responses**

| Status | When | Body |
|---|---|---|
| 202 | Accepted | `{ "runId": string }` |
| 409 | <condition> | `{ "error": "<code>" }` |

**Repeat-safety:** <what happens when the same call is sent twice.>

**Rules:**
- <Ordering, limits, or side effects a caller or implementer must know.>
```

Where a typed contract exists in code (a shared types package, an OpenAPI file), give the shape's name and where it lives and describe behaviour here; do not copy the type definition.

## `screens.md`

```markdown
# Screens

| Path | Screen | What the user does there | Nav |
|---|---|---|---|
| `/` | Today | Logs meals and sees the day against the goal | visible |

## Rules

- <Redirects, gates, and what happens on an unknown or invalid path.>
```

## `features/<area>.md`

```markdown
# <Area>

<One paragraph: what this area lets the user do and why it exists.>

## <Capability>

<Behaviour in the present tense: what the user does, what the system does in response,
including the unhappy paths that were designed.>

**Rules:**
- <A rule that holds across this capability (cite the decision).>
```

No status, no ticket IDs, no acceptance checklists. Those belong to plan steps.

## `architecture.md`

```markdown
# Architecture

<One paragraph: the system as a whole.>

## Components

| Component | Responsible for | Never does |
|---|---|---|
| <name> | ... | ... |

## How a request moves

<The main path through the components, as numbered steps or a small diagram.>

## Boundaries

- <A dependency or access rule between components, with its reason.>
```

## Topic docs and `evidence.md`

A topic doc opens with one paragraph saying what it governs, then states its rules under headings named for the thing ruled (a state, a limit, a stage), so that other docs can link to them.

`evidence.md` keeps one heading per probe or measurement with: the date, what was run, what was seen, and what it does not show. A decision that rests on a probe links to its heading.
