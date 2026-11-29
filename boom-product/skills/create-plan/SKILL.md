---
name: create-plan
description: Turn the project's docs (cross-checked against the original specification while it still exists, and a feature design when there is one) into an implementation plan in ./plan/NNN-name/ - an index.md plus step-1.md, step-2.md, ... - where each step is small enough to review, big enough to matter, and fixes every interface the implementer must honour. The planning model does the design thinking; a cheaper model implements one step at a time. Use when the user says "create the plan", "plan the implementation", "split this into steps", "break this down into implementation steps", or "write the plan files", typically after boom-product:create-docs or create-feature. Do NOT use to write docs from a specification (use boom-product:create-docs), to decide whether and how a feature fits (use boom-product:create-feature), to implement the steps, or for a quick in-chat task list.
argument-hint: "[plan name or existing plan folder]"
allowed-tools: Read Glob Grep Write Edit
---

# create-plan

Write a folder of step files that an implementing agent executes one at a time, with no design decisions left for it to make about interfaces.

User input (plan name or folder, and any steering): $ARGUMENTS

## Standing rules

These hold through every phase.

1. **The reader has none of this conversation.** Each step is picked up by an implementing agent (assume a model of Opus class) that sees `index.md`, one step file, the docs the step links to, and the codebase. "As discussed" and "the approach we agreed" are defects.
2. **The docs are the source of truth, and the plan links to them.** A durable fact (a route's responses, an entity's fields, a decision and its reason) lives in `docs/` and the step links to its heading. Do not restate it: a copy in the plan is a second version that drifts. The plan holds only what the docs do not: the slicing, the order, internal interfaces, acceptance criteria, and what to test.
3. **Interfaces are decided here. Internals are not.** Anything two modules or two steps share is fixed in the step, exactly: module boundaries, exported function and method signatures, shared types, error codes, events, file and package locations. Private helpers, local names, control flow inside a function, and test layout are the implementer's. Writing those too makes the plan the code written twice.
4. **A binding interface is checked against reality before it is written.** Every existing symbol, path, or type a step names is confirmed in the codebase first. The implementer will follow a wrong signature faithfully.
5. **Do not invent requirements.** A gap in the docs is asked about or recorded as an open question, never quietly filled. A gap in a public contract is fixed in the docs, not only in the plan.
6. **Tests are described by what and why, never how.** Name the behaviour that must be proven and the risk that makes it worth proving. Frameworks, test names, and mocking are the implementer's, unless the docs fix them.

## Phase 0: Locate the inputs and the target

**Entry:** the skill was invoked.

1. **Find the source.**

   | Situation | Source |
   |---|---|
   | The user names a plan folder holding `design.md` (written by `/boom-product:create-feature`) | That design, plus `docs/` |
   | A `docs/` folder exists and the whole product is to be planned | `docs/`, cross-checked against the specification if it still exists (step 5) |
   | Only a specification exists, no `docs/` | Say that plans link to docs and offer `/boom-product:create-docs` first. Proceed from the spec alone only if the user asks; steps then carry the facts themselves. |
   | No settled design at all | Say so and stop. This skill plans a settled design; it does not produce one. |

2. **Resolve the plan folder.** Plans live in `plan/NNN-name/`: a three-digit number and a short hyphenated name (`plan/001-job-service/`, `plan/002-webhooks/`). If `/boom-product:create-feature` already made the folder, use it. Otherwise take the next free number after the highest in `plan/`, starting at `001`.
3. **Never overwrite a plan.** If the folder already holds `index.md` or `step-*.md`, tell the user what is there and ask whether to replace it or take a new number.
4. **Read the source in full:** every doc under `docs/` that the work touches, always including `PRD.md` and `decisions.md`, and `design.md` when present.
5. **Cross-check the docs against the specification, if one still exists.** Ask for its path if the user has not given it and the docs were written from one; skip this step when there is none, as for a feature. Read the specification to its last line yourself, in this context: the reasons and edge cases in it inform the interface design, so this is not a check to hand to another agent. Steps still link only to the docs. Whatever the specification holds that the docs lack or state differently is a defect in the docs:

   | Found | Action |
   |---|---|
   | A binding rule, limit, contract, or decision missing from the docs | Add it to the doc that owns the topic, following that doc's form |
   | A doc that says something different from the specification | Ask the user which is right, since the docs may hold a later decision, then correct the loser |
   | Detail the docs left out on purpose (history, review notes) | Leave it out |

   Tell the user what you added or corrected before moving on. Do not carry a missing fact in the plan alone.
6. **Read the codebase.** CLAUDE.md or AGENTS.md, the real module names and conventions, how tests and coverage run today, and every piece of code the work will touch or call. For a greenfield project there is nothing to read; the first step establishes it.
7. **Sort the gaps.** A gap is a decision the docs left open, not a detail an engineer settles while implementing. Ask about the ones the design or slicing depends on, one question at a time. Keep the rest for Phase 3.

**Exit:** a settled source, docs that hold everything the specification binds, a safe plan folder, the relevant code read, no blocking gaps.

## Phase 1: Design the interfaces

**Entry:** Phase 0 complete.

This is the thinking the implementer is being spared. Work out, for the whole piece of work:

- **Modules and boundaries.** Which modules exist or are added, what each owns, and which may call which.
- **Shared types.** Every type that crosses a module boundary, with its exact fields.
- **Signatures.** Every exported function, method, handler, or component a different module or a later step calls: name, parameters, return type, and the errors it raises or returns.
- **Error codes and events.** The fixed list, with who produces and who handles each.
- **Locations.** The file or package each of the above lives in.

Public contracts (HTTP routes, stored data, screens) come from the docs and are linked, not redesigned. If one is missing or contradicts another doc, stop and settle it with the user; it then goes into the docs.

For an existing codebase, fit the design to what is there: reuse existing types and helpers by their real names, follow the existing layering, and confirm each name with a search (rule 4).

**Exit:** a complete interface design you could hand to several people working in parallel without them needing to talk.

## Phase 2: Slice into steps

**Entry:** Phase 1 complete.

List every requirement the source places on this work. The list is the checklist for Phase 5; it is not written to disk.

A good step is **small enough to review on its own and big enough to matter**:

| Property | Test |
|---|---|
| One outcome | The title states a result and needs no "and". |
| Vertical | It delivers behaviour someone or something can exercise, not a layer that only pays off later. |
| Leaves the codebase working | After the step, everything builds, all tests pass, and it could be merged. |
| Reviewable | A reviewer can hold the whole change in their head in one sitting. |
| Impactful | It would be worth its own pull request. If it only makes sense merged with the next step, merge them. |
| Backward-looking | It depends only on earlier steps, never on a later one. |

Split a step that needs more than about six acceptance criteria or touches unrelated areas. Merge steps when one produces something nothing uses yet.

Cases the table does not settle:

- **Shared types land as code early.** In a typed language, the step that first needs a shared type creates it in its real file, and later steps name that file. The compiler then checks what the plan could only assert.
- **Interim behaviour.** An early step often has to do something with inputs a later step handles properly. Choose the simplest safe behaviour, label it interim, and name the step that replaces it. This is the one kind of behaviour the plan may add beyond the docs.
- **Cross-cutting requirements** (error handling, logging, validation) get no step of their own. Each step carries the part that applies to what it introduces.
- **Doc changes ride with the code that makes them true.** For a feature, each passage listed in `design.md` under "Docs to update" is assigned to the step whose code changes it, and each new decision row to the step that puts the decision into effect. Docs never run ahead of the code on the main branch.

Ordering:

- **Step 1 is a walking skeleton**: the thinnest end-to-end path, including the test and coverage tooling. For a feature in an existing codebase, it is the thinnest path through the new behaviour.
- Put the riskiest or least certain parts early, where a surprise is cheapest.
- **No step is "write the tests", "cleanup", or "update the docs".** Tests and doc edits ship in the step with the behaviour they belong to.

**Exit:** an ordered list of steps, each with a title, a brief, its dependencies, and the interfaces from Phase 1 it introduces.

## Phase 3: Outline approval

**Entry:** Phase 2 complete.

Show the outline and wait:

```
Plan outline -> plan/NNN-name/

| # | Step | Brief | Introduces | Depends on |
|---|------|-------|------------|------------|
| 1 | ...  | ...   | <modules, types, signatures> | - |

Interface decisions worth a look: <the few choices in Phase 1 the user might disagree with>
Open questions: <list, or "none">
```

Mark each open question with the step it affects and whether that step can be implemented without it. An unanswered question goes into the index, and a step it blocks says so at the top of its Scope.

**Do not write any file before the user approves the outline.** Step boundaries and interfaces are cheap to change here and expensive to change across ten written files.

**Exit:** the user approved the outline.

## Phase 4: Write the plan

**Entry:** outline approved.

Read `${CLAUDE_SKILL_DIR}/references/templates.md` and follow it.

Write `step-1.md`, `step-2.md`, ... in order, then `index.md` last so its briefs describe what was actually written. Use exactly these names, flat in the plan folder, beside `design.md` when there is one.

Where drafts go wrong:

- **Restating instead of linking.** A step that copies a route's response table from `docs/api/jobs.md` has made a second version. Link to the heading and say what the step does with it. The exception is a fact that is not in the docs yet because this plan introduces it: the step states it and lists the doc passage to update.
- **Vague interfaces.** "Add a function to validate the input" leaves the design to the implementer. Give the signature, where it lives, what it returns, and how it fails.
- **Interfaces that drift between steps.** A type introduced in step 2 and used in step 5 has the same name and fields in both. Later steps name the file it lives in.
- **Acceptance criteria that are not observable.** Each one describes behaviour checkable from outside the code and plainly met or not. "Works correctly" is not a criterion.
- **Too much.** A step is typically one to two screens. Past that, it is too big or it has drifted into internals.

**Exit:** all step files and `index.md` exist in the plan folder.

## Phase 5: Verify and hand off

**Entry:** all files written.

Check the written plan and fix what fails:

1. Every item on the Phase 2 list is covered by a step. Nothing was dropped; nothing was added as a requirement beyond labelled interim behaviour.
2. Every link into `docs/` resolves to a file and heading that exist.
3. Every existing symbol and path named under Interfaces exists in the codebase as written. Every new one is introduced by exactly one step, and no step uses one before the step that introduces it.
4. Each step, read with only `index.md` and its linked docs, defines every term it uses and refers to nothing from this conversation.
5. Every acceptance criterion has a matching Testing entry.
6. For a feature, every entry in `design.md` under "Docs to update" and every new decision appears in exactly one step.
7. The index lists every step file in order, and each brief matches its file.

Then report: the folder, the step list, open questions, and that implementation starts by giving an agent `index.md` and `step-1.md`. If a specification was cross-checked in Phase 0, say what was added to or corrected in the docs, and tell the user they are free to delete the specification now: the docs and the plan hold everything it bound. Do not delete or move it yourself. Do not start implementing; the plan is the deliverable.

## Gotchas

- Slicing by layer (models, then services, then UI) produces steps that cannot be exercised or reviewed for value on their own. Slice by behaviour.
- A signature written from memory of the codebase is wrong often enough to matter. Search for every existing name before writing it into a step.
- Skimming the specification because "the docs already cover it" defeats the cross-check. The omissions are in the parts that looked covered. Read it to the end.
- A fact found only in the specification and written only into a step is gone once the plan is built. Put it in the docs and link.
- Copying doc content into steps "so the step is self-contained" recreates the three-copies problem the docs folder exists to end. Link.
- Specifying private helpers and control flow leaves the implementer nothing to adapt when the real code disagrees. Fix what crosses a boundary and stop.
- A trailing "add tests" or "update docs" step means every earlier step was merged unproven or with stale docs. Fold them in.
- Filling a gap with a plausible invention hides a decision the user never made. Ask, or list it under open questions.
- Writing `index.md` first leaves briefs that no longer match steps revised during writing. Write it last.
- Renamed step files (`step-01.md`, `01-setup.md`) break the convention agents are told to follow. Keep `step-N.md`.

Add an entry here whenever this skill produces a plan that needed correcting: what went wrong, and what to do instead.
