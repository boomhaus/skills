# Plan File Templates

Templates for the files `create-plan` writes into `plan/NNN-name/`. Keep the section headings and their order so implementing agents find the same thing in the same place in every step. A section with nothing to say gets one line saying so, not removal.

## Step file: `step-N.md`

```markdown
# Step N: <outcome, stated as a result>

## Goal

<Two or three sentences: what exists after this step that did not before, and why it
matters.>

## Read first

- [<doc heading>](../../docs/<file>.md#<anchor>) - <what to take from it for this step>
- `<path/to/existing/code>` - <why the implementer needs to look at it>

## Scope

**In scope**
- <what this step delivers>

**Out of scope**
- <nearby work that belongs to a later step or to no step, so the implementer does not
  drift into it>

## Interfaces (binding)

Implement these exactly as written. If one cannot be built as written, or conflicts with
the code or the docs, stop and report the conflict. Do not adapt it.

**Uses (already exists)**
- `<symbol>` in `<path>` - <what this step calls it for>

**Adds or changes**

<For each: the file or package it lives in, then the exact shape in a code block in the
project's language.>

    // src/jobs/limits.ts
    export type LimitCheck = { allowed: true } | { allowed: false; code: "tenant_job_limit" };
    export function checkJobLimit(db: Database, tenantId: string): Promise<LimitCheck>;

<Then, in prose where the signature cannot say it: what it guarantees, how it fails, and
who may call it.>

## Left to the implementer

<One or two lines naming what is deliberately not specified: private helpers, internal
structure, test layout.>

## Design notes

- **<Choice specific to this step>.** <Why, linking the decision (`D014`) in
  docs/decisions.md where one governs it.>

## Acceptance criteria

- [ ] <Observable behaviour that is plainly met or not met.>

## Testing

Coverage target: 100% of the code this step adds or changes.

- **<Behaviour, branch, error path, or boundary to prove>**: <why it matters, what
  breaks or goes unnoticed if it is wrong>.

<If something cannot be covered, say what and why.>

## Docs to update

- `docs/<file>.md`, "<heading>": <what the passage must say once this step lands>.
- `docs/decisions.md`: add `D0NN` - <decision> / <why> / <rejected> / <revisit when>.

<"None" when the docs already describe what this step builds, as they do in a plan
written from fresh docs.>

## Depends on

<Earlier steps this one requires, each with what it provides. "None" for step 1.>
```

### Notes on filling it in

- **Goal** is the outcome, not the activity: "Users can sign in with a magic link", not "Implement the auth module".
- **Read first** replaces restated context. Link to the heading that owns the fact, with a few words on what to take from it. Paths are relative to the step file, so docs are two levels up.
- **Interfaces (binding)** holds everything another module or a later step relies on. Use the project's own language for the shapes. A public contract that the docs already define is linked under Read first and not repeated here; list here only the code-level shape that implements it.
- **Design notes** hold choices specific to this step. Project-wide decisions are cited by ID, not re-argued.
- **Acceptance criteria** describe behaviour, not implementation: "A request without a token gets a 401 and no data", not "The middleware calls `verifyToken`".
- **Testing** entries say what and why only.
- **Docs to update** is written so the implementer can make the edit without judgement. `/boom-product:update-docs` runs after the step and catches what this list missed.

## Index file: `index.md`

```markdown
# <Product or feature name>: Implementation Plan

**Status:** planned

<One paragraph: what is being built, for whom, and why now.>

## Sources

- [PRD](../../docs/PRD.md)
- [Decisions](../../docs/decisions.md)
- <other docs this plan builds from, one line each>
- [Feature design](design.md) <when the plan came from boom-product:create-feature>

## How to use this plan

Steps are implemented in order, one at a time. To work on a step:

1. Read this file, then only that step's file and what it lists under "Read first".
2. Implement it. The "Interfaces (binding)" section is fixed: if an interface cannot be
   built as written, stop and report instead of changing it.
3. Meet every acceptance criterion, bring coverage of the code the step adds or changes
   to 100%, and leave all tests passing.
4. Make the edits under "Docs to update", then run `/boom-product:update-docs` on the
   step's diff.
5. Tick the step below. Set Status to "in progress" on the first step and "built" on the
   last.

Do not start a step whose dependencies are not ticked.

## Shape of the work

<The modules involved and how they relate, in a short list or small diagram: enough to
place any single step. Link to docs/architecture.md for the system as a whole.>

## Steps

- [ ] **[Step 1: <title>](step-1.md)** - <One or two sentences: what it delivers.>
      Depends on: none.
- [ ] **[Step 2: <title>](step-2.md)** - <brief> Depends on: 1.

## Open questions

<Decisions left open, each with the step it affects. "None" if none.>
```

Status is one of `planned`, `in progress`, `built`. A built plan is history: the docs, not the plan, describe the system from then on.
