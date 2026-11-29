---
name: create-feature
description: Work out whether and how a new feature belongs in an existing codebase before any planning. Surveys the code for an existing, close, or competing feature and for a smaller change that would give the same result, checks the idea against the PRD and recorded decisions, presents options for the user to choose from, then writes the chosen design and the list of doc passages it changes to plan/NNN-name/design.md. Use when the user says "create a feature", "I want to add a feature", "design this feature", "how would X fit into the codebase", or "should we build X". Do NOT use for a brand-new product from a specification (use boom-product:create-docs), to split a settled design into steps (use boom-product:create-plan), or to implement anything.
argument-hint: "[the feature idea]"
allowed-tools: Read Glob Grep Write
---

# create-feature

Take a feature idea, find the cheapest change that meets the need behind it, and write the design that `/boom-product:create-plan` turns into steps.

The feature idea: $ARGUMENTS

## Standing rules

These hold through every phase.

1. **Solve the need, not the request.** The user asked for a feature; what they have is a need. The best outcome is often that it already exists, that a close feature takes a small extension, or that a change elsewhere makes it unnecessary. Look for those before designing anything new.
2. **Claims about the codebase carry a path.** "There is already an export job" names the file. A fit analysis built on a guess about the code sends the plan in the wrong direction.
3. **The user chooses the approach.** Present options with what each costs and leaves out, recommend one, and wait. Do not design the option you prefer before it is chosen.
4. **Public contracts are settled here.** New or changed routes, stored data, and screens are specified completely in the design, because the plan treats them as given. Internal interfaces are left to `/boom-product:create-plan`.
5. **Nothing is implemented or edited.** This skill writes one file, `design.md`. Docs are not edited here: each doc change lands later, in the step whose code makes it true.

## Phase 0: Understand the need

**Entry:** the skill was invoked.

1. **State the need back in a sentence:** who has the problem, what they cannot do today, and how they would know it is solved. If you cannot, ask, one question at a time.
2. **Read `docs/PRD.md` and `docs/decisions.md` in full**, if they exist. They are short and you need them in mind throughout. Read other docs only when a later phase points at them. With no docs folder, read CLAUDE.md or AGENTS.md and the README instead, and say that the fit check will rest on the code alone.

**Exit:** a one-sentence need the user agrees with.

## Phase 1: Survey the codebase

**Entry:** Phase 0 complete.

Find out what is already there. In a codebase too large to search comfortably in this context, dispatch `Explore` agents in a single message, one per question, and ask each for paths and a conclusion, not file contents.

| Question | What a useful answer looks like |
|---|---|
| Does this already exist, fully or in part? | The feature and its entry points, with what it lacks against the need |
| What is closest to it? | The nearest feature, how it is built, and where it could be extended |
| Does anything compete with it? | A feature that does an overlapping job a different way, which the new one would duplicate or contradict |
| Would a small change elsewhere meet the need? | A default, limit, config value, or existing option that, changed, removes the need for a feature |
| What would it have to touch? | The modules, tables, routes, and screens a new implementation would add to or modify |
| What conventions would it follow? | How comparable features are structured, named, and tested here |

**Exit:** each question answered with paths, or answered "nothing found" after a real search.

## Phase 2: Fit check

**Entry:** Phase 1 complete.

Hold the idea against what the project has already decided:

- **PRD scope.** Is it inside the stated scope, or listed under what the product does not do? A non-goal is not a veto, but building against one is a decision the user makes knowingly.
- **PRD principles.** Does it cut against one?
- **Decisions.** Which rows of `decisions.md` does it depend on, and which would it overturn? List them by ID. An overturned decision needs a new superseding row; check its "Revisit when" to see whether the condition has in fact arrived.
- **Data and contracts.** Does it change the meaning of stored data or of a response an existing caller relies on?

**Exit:** a short list of conflicts and dependencies, each with its PRD heading or decision ID. "None" is a valid result.

## Phase 3: Options

**Entry:** Phase 2 complete.

Lay out the real options. Include every one of these that the survey supports, and leave out the ones it does not:

- **Already covered** - the need is met today; say how.
- **Small change elsewhere** - the adjustment found in Phase 1.
- **Extend the close feature** - what is added to it.
- **New feature** - built alongside what exists.
- **Not now** - when the fit check shows it works against the product as defined.

```
Need: <the sentence from Phase 0>

| Option | What changes | Size | What it leaves unmet | Conflicts |
|---|---|---|---|---|
| A. Raise the upload cap for this job type | one config value, 1 doc line | tiny | files over 100 MB | none |
| B. Add chunked upload | 2 new routes, 1 table, client helper | ~5 steps | nothing | overturns D018 |

Recommendation: <option, and the one or two reasons that decide it>
```

Size is rough: tiny (one edit), small (one step), or an estimated number of steps.

**Wait for the user to choose.** If they choose an option that is tiny or already covered, say that it needs no plan, describe the change in a few lines, and stop here.

**Exit:** the user chose an option that needs a plan.

## Phase 4: Design the chosen option

**Entry:** an option chosen.

Design only what was chosen, to the level a planner can slice without making product decisions:

1. **Behaviour.** What a user or caller can now do and what the system does in response, including the designed unhappy paths.
2. **Public contract changes, in full.** Every new or changed route (request, responses, errors, repeat-safety), entity or field (type, lifecycle, invariants), and screen. Write them in the form the project's docs use, so they can be moved into the docs unchanged.
3. **Where it lives.** The existing modules it extends and the new ones it adds, by path, following the conventions found in Phase 1.
4. **New decisions.** Each choice made here that a future reader might reverse, as a row for `decisions.md` with status `proposed`: decision, why, what was rejected, when to revisit. Include a superseding row for each decision the feature overturns.
5. **Open questions.** Anything the user has not settled, with what it blocks.

Ask about a gap the design depends on; do not fill it with a guess.

**Exit:** a design with no product decision left for the planner.

## Phase 5: Docs impact

**Entry:** Phase 4 complete.

If the project has a docs folder, invoke `/boom-product:update-docs` in **report-only** mode, with the designed change as its input: the behaviour before and after, the contract changes, the names added or changed. Say explicitly that the change is proposed and not implemented. It returns the passages the feature will make stale or incomplete and any it conflicts with.

Take its findings into the design as the "Docs to update" list. A conflict it reports that Phase 2 missed goes back to the user before the design is written.

With no docs folder, skip this phase and say so in the design.

**Exit:** a list of affected passages, or a stated reason there is none.

## Phase 6: Write the design and hand off

**Entry:** Phase 5 complete.

1. **Resolve the plan folder:** `plan/NNN-name/`, where `NNN` is the next free three-digit number after the highest in `plan/` (starting at `001`) and `name` is a short hyphenated name for the feature. Never write into a folder that already exists.
2. **Write `design.md`** there, following `${CLAUDE_SKILL_DIR}/references/design-template.md`.
3. **Report:** the folder, the chosen approach in two lines, decisions proposed or overturned, the count of doc passages affected, and open questions. The next step is `/boom-product:create-plan` with this folder. Do not start it yourself unless asked.

## Gotchas

- Designing the requested feature before searching for an existing one produces a duplicate with a better name. Survey first.
- "Nothing similar exists" after one keyword search is a guess. Search for the behaviour under the names a previous author might have used.
- Presenting one option with a rival added for show takes the choice away from the user. If only one option is real, say so plainly.
- A design that says "add an endpoint for X" leaves the contract to the planner, who is told not to invent one. Specify the request, responses, and errors.
- Editing the docs now, before the code exists, makes them describe a system that is not there. List the passages; the steps make the edits.
- Running boom-product:update-docs in its default mode here would edit docs for a change that has not happened. Ask for report-only.
- A feature that overturns a decision without saying so lands as a silent contradiction in `decisions.md`. Name the ID and draft the superseding row.

Add an entry here whenever this skill produces a design that needed correcting: what went wrong, and what to do instead.
