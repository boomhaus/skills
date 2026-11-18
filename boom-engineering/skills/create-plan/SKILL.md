---
name: create-plan
description: Split a finished specification into a sequential implementation plan of small, independently reviewable steps (step-1.md, step-2.md, ...) plus an index.md directory, written to ./plan unless another folder is given. Each step carries its goal, architecture, design decisions with reasoning, acceptance criteria, and what to test and why. Use at the end of a spec or design conversation when the user says "create the plan", "split this spec into steps", "break this down into implementation steps", "turn the spec into a plan", or "write the plan files". Do NOT use to design or brainstorm the specification itself, to implement the steps, or for a quick in-chat task list.
argument-hint: "[output folder, default ./plan]"
allowed-tools: Read Glob Grep Write Edit
---

# create-plan

Turn the specification agreed in this conversation into a folder of step files an implementing agent can execute one at a time.

User input (optional output folder and any steering): $ARGUMENTS

## Standing rules

These hold through every phase.

1. **The reader has none of this conversation.** Each step is picked up by an implementing agent (assume a model of Opus class) that sees `index.md`, one step file, and the codebase. Anything it needs from the discussion has to be written into the step. "As discussed", "the approach we agreed", and references to the conversation are defects.
2. **The specification is the source of truth.** Carry over its decisions and their reasoning. Do not invent requirements, and do not quietly resolve a gap: ask, or record it as an open question.
3. **Decisions, not instructions.** A step states what must be true, how it fits the architecture, and why. It does not dictate file-by-file edits or contain implementation code. Contracts the spec fixed (an API shape, a schema, a CLI signature) are decisions and belong in the step.
4. **Tests are described by what and why, never how.** Name the behavior that must be proven and the risk that makes it worth proving. Leave test names, frameworks, mocking strategy, and file layout to the implementer, unless the spec fixed them.

## Phase 0: Locate the spec and the target

**Entry:** the skill was invoked.

1. **Find the specification.** It is normally the design worked out earlier in this conversation; if the user points at a file, read it. If there is no specification, or it is still a sketch with the main decisions open, say so and stop. This skill splits a settled spec; it does not write one.
2. **Resolve the output folder.** Use the folder the user named, otherwise `./plan`.
3. **Check the folder before writing anything.** If it already holds an `index.md` or `step-*.md` files, tell the user what is there and ask whether to replace it or use a different folder. Never overwrite an existing plan without that answer.
4. **Ground the plan in the codebase.** Read the project's CLAUDE.md / AGENTS.md and enough of the code to know the real module names, conventions, and how tests and coverage are run today. Steps that name things which do not exist send the implementer hunting. For a greenfield project there is nothing to read; the first step will establish it.
5. **Sort the gaps.** A gap is a decision the spec left open, not a detail an engineer would settle while implementing. If the slicing itself depends on a gap, ask the user now, one question at a time. Keep the rest for the outline in Phase 2.

**Exit:** a settled spec, a safe output folder, and no blocking gaps.

## Phase 1: Slice the spec into steps

**Entry:** Phase 0 complete.

List every requirement and decision in the spec for yourself first. This inventory is the checklist for Phase 4; it is not written to disk.

Then cut the steps. A good step is **small enough to review on its own and big enough to matter**:

| Property | Test |
|---|---|
| One outcome | The title states a result and needs no "and". |
| Vertical | It delivers behavior someone or something can exercise, not a layer ("all the types", "the database tables") that only pays off later. |
| Leaves the codebase working | After the step, everything builds, all tests pass, and it could be merged. |
| Reviewable | A reviewer can hold the whole change in their head in one sitting. |
| Impactful | It would be worth its own pull request. If it only makes sense merged with the next step, merge them. |
| Backward-looking | It depends only on earlier steps, never on a later one. |

Split a step when it needs more than about six acceptance criteria or touches unrelated areas. Merge steps when one produces something nothing uses yet.

Two cases the table does not settle:

- **Interim behavior.** An early step often has to do something with inputs a later step will handle properly. Choose the simplest safe behavior, and in the step label it as interim and name the step that replaces it. This is the one kind of behavior the plan may add beyond the spec.
- **Cross-cutting requirements** (error handling, exit codes, logging, validation) do not get a step of their own. Each step carries the part that applies to what it introduces.

A step depends on every earlier step that must be in place for its acceptance criteria to be met, not only the ones whose code it touches.

Ordering:

- **Step 1 is a walking skeleton**: the thinnest end-to-end path, including the test and coverage tooling. Coverage is measured from the first step, so the means to measure it has to exist from the first step.
- Put the riskiest or least certain parts early, where a surprise is cheapest.
- **No step is "write the tests", "cleanup", or "polish".** Tests ship with the behavior they prove, in the same step. A trailing test step means every earlier step was merged unproven.

**Exit:** an ordered list of steps, each with a title, a one-to-two sentence brief, and the earlier steps it depends on.

## Phase 2: Outline approval

**Entry:** Phase 1 complete.

Show the user the outline and wait:

```
Plan outline -> <output folder>

| # | Step | Brief | Depends on |
|---|------|-------|------------|
| 1 | ...  | ...   | -          |

Open questions: <list, or "none">
```

List each open question with the step it affects, and mark the ones a step cannot be implemented without. The user may answer them now or approve with them open. An unanswered question goes into the index, and a step it blocks says so at the top of its Scope section, so the implementer stops and asks instead of guessing.

**Do not write any file before the user approves the outline.** Step boundaries are cheap to change here and expensive to change across ten written files. If the user changes the outline, revise it and show it again.

**Exit:** the user approved the outline.

## Phase 3: Write the plan

**Entry:** outline approved.

Read `${CLAUDE_SKILL_DIR}/references/templates.md` for the step and index templates and follow them.

Write `step-1.md`, `step-2.md`, ... in order, one file per step, then `index.md` last so its briefs describe what was actually written. Use exactly these file names, flat in the output folder.

While writing each step, reread the standing rules. The points where drafts go wrong:

- **Shared context is repeated, not referenced.** If three steps need to know the same architectural fact or principle, each of the three states it. A step that says "see step 2 for the architecture" forces the implementer to load context it was meant to be spared. Repetition across step files is intended.
- **Every design decision carries its reasoning**, and the rejected alternative where the spec discussion considered one. A project-wide decision goes under Principles; a decision specific to this step's area goes under Design decisions. An implementer who knows why can handle the case the plan did not foresee; one who only knows what will guess.
- **Acceptance criteria are observable and binary.** Each one describes behavior that can be checked from outside the code and is plainly met or not met. "Works correctly" and "is well tested" are not criteria.
- **The testing section aims at 100% coverage of the code the step adds or changes**: every behavior, branch, error path, and boundary gets an entry saying what must be proven and why it matters. If something truly cannot be covered, the step says what and why instead of leaving it out silently.
- **Just enough.** A step is a brief for a capable engineer, typically one to two screens. If it is growing past that, the step is too big or it is drifting into implementation detail.

**Exit:** all step files and `index.md` exist in the output folder.

## Phase 4: Verify and hand off

**Entry:** all files written.

Check the written plan and fix what fails:

1. Every item in the Phase 1 inventory is covered by a step. Nothing in the spec was dropped. Nothing was added as a requirement that the spec does not contain, apart from labeled interim behavior; details the spec did not address are left to the implementer or listed as open questions.
2. Each step, read with only `index.md` beside it, defines every term it uses and refers to nothing from this conversation.
3. No step depends on a later step, and each could be merged with the tests passing.
4. Every acceptance criterion has a matching entry in that step's testing section.
5. The index lists every step file, in order, and each brief matches its file.

Then report to the user: the folder, the step list, any open questions, and that implementation starts by giving an agent `index.md` and `step-1.md`. Do not start implementing; the plan is the deliverable.

## Gotchas

- Slicing by layer (models, then services, then UI) produces steps that cannot be exercised or reviewed for value on their own. Slice by behavior.
- A step that says "as described in the spec" or "per our discussion" points at something the implementer cannot see. Write the content into the step.
- Testing sections drift into how ("use a mock server", "add `foo.test.ts`"). Say what must be proven and why, and stop.
- A final "add tests" or "reach 100% coverage" step defeats the per-step coverage goal. Fold the tests into the steps that add the behavior.
- Filling a gap in the spec with a plausible invention makes the plan look complete and hides a decision the user never made. Ask, or list it under open questions.
- Writing `index.md` first leaves briefs that no longer match steps revised during writing. Write it last.
- Zero-padded or renamed files (`step-01.md`, `01-setup.md`) break the convention agents are told to follow. Keep `step-N.md`.

Add an entry here whenever this skill produces a plan that needed correcting: what went wrong, and what to do instead.
