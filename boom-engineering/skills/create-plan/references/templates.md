# Plan File Templates

Templates for the files `create-plan` writes. Keep the section headings and their order so implementing agents find the same thing in the same place in every step. A section with nothing to say gets one line saying so, not removal.

## Step file: `step-N.md`

```markdown
# Step N: <outcome, stated as a result>

## Goal

<Two or three sentences: what exists after this step that did not before, and why it
matters to the project.>

## Context

<What the project is, in a sentence or two. What earlier steps have already put in
place that this step builds on. Written for a reader who has seen nothing else.>

## Scope

**In scope**
- <what this step delivers>

**Out of scope**
- <nearby work that belongs to a later step or to no step, so the implementer does not
  drift into it>

## Architecture

<The part of the overall architecture this step touches: the components involved, their
responsibilities, how data and control move between them, and where this piece sits in
the whole. Name real modules and paths where they exist. Include contracts the spec
fixed (API shapes, schemas, signatures).>

## Design decisions

- **<Decision>.** <Why. What was rejected and why, where the spec settled one.>

## Principles

- <A principle that governs choices in this step, with the reason for it.>

## Acceptance criteria

- [ ] <Observable behavior that is plainly met or not met.>

## Testing

Coverage target: 100% of the code this step adds or changes.

- **<Behavior, branch, error path, or boundary to prove>**: <why it matters, what
  breaks or goes unnoticed if it is wrong>.

<If something cannot be covered, say what and why.>

## Depends on

<Earlier steps this one requires, each with what it provides. "None" for step 1.>
```

### Notes on filling it in

- **Goal** is the outcome, not the activity: "Users can sign in with a magic link", not "Implement the auth module".
- **Context** and **Architecture** restate shared facts in every step that needs them. Do not point to another step for them.
- **Design decisions** hold choices specific to this step's area. **Principles** hold the project-wide rules that apply here (for example "the domain layer never imports from the transport layer, so it can be tested without a server").
- **Acceptance criteria** describe behavior, not implementation: "A request without a token gets a 401 and no data", not "The middleware calls `verifyToken`".
- **Testing** entries say what and why only. No test names, frameworks, mocks, or file locations unless the spec fixed them.

## Index file: `index.md`

```markdown
# <Project or feature name>: Implementation Plan

<One paragraph: what is being built and for whom.>

## How to use this plan

Steps are implemented in order, one at a time. To work on a step: read this file, then
only that step's file. Implement it, meet every acceptance criterion, bring coverage of
the code the step adds or changes to 100%, and leave all tests passing. Then tick the
step below. Do not start a step whose dependencies are not ticked.

## Architecture overview

<The whole system in brief: main components, how they relate, and the boundaries
between them. Enough to place any single step.>

## Principles

- <Project-wide principle, with its reason.>

## Steps

- [ ] **[Step 1: <title>](step-1.md)** - <One or two sentences: what it delivers.>
      Depends on: none.
- [ ] **[Step 2: <title>](step-2.md)** - <brief> Depends on: 1.

## Open questions

<Decisions the specification left open, each with the step it affects. "None" if none.>
```
