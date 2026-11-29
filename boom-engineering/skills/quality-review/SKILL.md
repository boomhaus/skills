---
name: quality-review
description: Review a change strictly for structure and maintainability, looking first for a restructuring that keeps behaviour and deletes complexity (branches, flags, wrappers, layers), then for spaghetti growth, files pushed past 1,000 lines, logic in the wrong layer, duplicated helpers, and loose type boundaries. Ends with a verdict against a stated approval bar. Use when the user asks for a "strict review", "quality review", "code quality audit", "maintainability review", "thermo-nuclear review", or says "is there a simpler way to structure this", "this PR feels messy", or "be harsh on this diff". Do NOT use to find bugs, security issues, or missing tests (use boom-engineering:code-review), for style or formatting, or to carry out the refactor itself.
argument-hint: "[PR number, branch, or path; default: the current branch's changes]"
allowed-tools: Read Grep Glob Bash(git diff:*) Bash(git log:*) Bash(git merge-base:*) Bash(git status:*) Bash(git show:*) Bash(gh pr diff:*) Bash(gh pr view:*) Bash(wc:*)
---

# Quality Review

A strict review of how a change is built, not whether it works. The aim is higher than local cleanup: find the restructuring that makes the change smaller, more direct, and obvious in hindsight, and hold the change to an approval bar that "it works" does not meet.

What to review: $ARGUMENTS

## Standing rules

These hold through every phase.

1. **Behaviour stays the same.** Every restructuring you propose must leave behaviour unchanged, including error order and what happens on partial failure. If the simpler shape does change something observable (a failure that is now caught, a second accepted input shape that goes away), say so on a `Behaviour change:` line under the remedy and why it is acceptable; never present it as neutral. A bug noticed in passing gets one line at the end of the report; it is not the subject of this review.
2. **Claims about the code carry a path.** "There is already a helper for this" names the file and the symbol. "This file crosses 1,000 lines" gives the count before and after. An unchecked claim sends the author into a rewrite that does not work.
3. **Delete, do not relocate.** Each remedy says what disappears: which branches, flags, wrappers, files, or concepts. A remedy that adds a layer to hold the same complexity is not a remedy.
4. **Review the change, not the codebase.** Mess that was already there is in scope only when the diff touches it, makes it worse, or it stands in the way of the simpler shape.
5. **Report only.** Do not edit code. The author decides which restructuring to take.
6. **Few findings, each one worth acting on.** When a structural problem exists, cosmetic notes are left out. Ten nits hide the one comment that matters.

## Phase 0: Resolve the change

**Entry:** the skill was invoked.

| Input | Change to review |
|---|---|
| A PR number or URL | `gh pr diff`, with `gh pr view` for the description |
| A branch name | That branch against its merge base with the default branch |
| A path | The current branch's changes under that path |
| Nothing | The current branch against its merge base, plus uncommitted changes |

If the change is empty, say so and stop. If the user wants bugs found, point to `/boom-engineering:code-review` and stop.

If the change is TypeScript and `boom-typescript:ts-architecture` is available, apply it as well; this skill does not repeat its rules.

**Exit:** a non-empty diff and the list of files it touches.

## Phase 1: Understand before judging

**Entry:** Phase 0 complete.

1. **State what the change is for** in one or two sentences, from the diff and the PR description. A simpler shape can only be judged against the purpose.
2. **Read each changed file whole**, not only its hunks. Whether a new branch lands in an already busy function, and how large the file has become, are not visible in a hunk.
3. **Read what the change leans on:** the callers of what it modifies, and the module that owns each concept it touches.
4. **Search for what already exists.** For each new helper, type, or mechanism, search for one that does the same job under the names an earlier author might have used.
5. **Count lines** for any changed file near 1,000, before and after. Leave out generated files, fixtures, and lock files.

**Exit:** you can say what the change does, where its logic lives, and what nearby code it could have used.

## Phase 2: Look for the simpler shape

**Entry:** Phase 1 complete. Do this before listing any smell, because a reframing often makes several of them moot.

Ask of the change as a whole:

- Could it be reframed so that whole branches, modes, helpers, or layers are never needed?
- Is there an existing mechanism (a registry, a dispatcher, an event or plugin point) this feature could plug into, so that it needs no code path of its own?
- Would a different state model or data shape make the conditionals impossible instead of centralised?
- Could the special case become the default flow with fewer exceptions?

When a candidate appears, write it down concretely: the new shape in a few lines or a short sketch, what gets deleted, and why behaviour is unchanged. Then check it against the code (rule 2). Drop a candidate that does not survive the check; do not report it as a possibility.

A refactor inside the diff gets the same test: if it moved code without reducing what a reader must hold in mind, say so and ask what it deleted.

**Exit:** zero or more verified restructurings, each with its deletions named.

## Phase 3: Check for structural regressions

**Entry:** Phase 2 complete.

A row marked **blocker** blocks approval unless the author has given a clear justification in the PR. The others are findings.

| Signal in the diff | Weight | Preferred remedy |
|---|---|---|
| A file goes from under 1,000 lines to over because of this change | Blocker | Decompose first: extract a module, subcomponent, or helper. Waive only for a compelling structural reason and a file that is still clearly organised |
| A special-case branch, one-off boolean, or nullable mode added to an unrelated or already busy flow | Blocker | Move it behind the abstraction that owns the concept, or change the model so the branch is not needed |
| Feature checks scattered through shared code, or logic placed in the wrong layer or package | Blocker | Move the logic to the module that owns the concept |
| A new helper that duplicates one the codebase already has | Blocker | Reuse the existing one, named by path |
| A wrapper, pass-through, or identity abstraction; a generic mechanism hiding a simple data shape | Blocker | Delete it and keep the direct flow |
| Casts, `any`, `unknown`, optional parameters, or a silent fallback covering an unclear invariant | Finding | Make the boundary explicit with a typed model or shared contract |
| Copy-pasted logic, or the same condition chain repeated | Finding | Extract it, or replace the chain with a typed model or explicit dispatcher |
| Independent work run in sequence, or related updates that can leave state half applied | Finding, only when the cleaner structure is obvious | Run in parallel, or make the update atomic. Not a place for micro-optimisation |
| "Temporary" branching with no removal path | Finding | Ask what removes it, or build the permanent shape now |

**Exit:** every signal checked, each hit tied to a file and line.

## Phase 4: Verify, rank, and report

**Entry:** Phases 2 and 3 complete.

1. **Re-check each finding** against rules 1 to 3. Drop any whose remedy changes behaviour, rests on an unchecked claim, or only relocates complexity.
2. **Rank:** structural regressions, then missed restructurings, then branching growth, then boundary and type-contract problems, then file size, then modularity, then legibility.
3. **Cut the tail.** With a blocker present, drop legibility notes.

Report in this form:

```
Change: <what was reviewed, and what it is for, in one or two sentences>

Verdict: Approve | Request changes
<one sentence: the main reason>

Blockers
1. <file:line> <what the change does to the structure>
   Simpler shape: <the remedy, concretely>
   Deletes: <what disappears>
   Behaviour change: <only if there is one, and why it is acceptable>

Findings
<same form, ranked>

Also noticed
<bugs or other points outside this review, one line each, or omit>
```

**Approval bar.** Do not approve because behaviour looks correct. Approve only when there is no unjustified blocker from Phase 3 and no verified restructuring from Phase 2 that would delete substantial complexity. Otherwise request changes and say exactly what would clear the bar.

**Tone.** Direct and serious, never rude. State a structural problem as a problem, not as a mild suggestion, and put it as something the author can act on: "this adds another special case to an already busy flow; can it move behind its own abstraction?", "this refactor moves the complexity without deleting any; is there a way to make the model itself simpler?".

## Gotchas

The first three were seen in a trial run; the rest are failures to expect.

- Removing a wrapper but keeping the separate code path it served. In the trial, a pass-through notifier class was replaced by injecting the channel directly, when registering a channel with the existing notifier would have removed the path, the dependency, and two branches. Ask what existing mechanism could absorb the feature before trimming the new one.
- Tightening accepted input as part of a "cleaner boundary" (dropping a second message shape, making an optional field required) without saying it changes behaviour.
- Letting "Also noticed" grow into a second review. One line each, and point to `/boom-engineering:code-review`.
- Softening a structural problem into "consider" or "might be nicer". If it blocks, say it blocks.
- Stopping at "this could be cleaner" or "maybe rename this" when the real issue is the shape of the change.
- Proposing a new abstraction as the remedy for complexity. Check first whether something can be deleted.
- Saying a canonical helper exists without opening it. Its signature or behaviour may not fit.
- Judging file size from the hunks. Count the whole file.
- Reporting mess the diff did not touch.
- Proposing a restructuring that changes error handling or ordering and calling it behaviour-preserving. Label it.
- Blocking on a parallelisation that only saves time. It counts here only when it also makes the flow simpler.

Add an entry here whenever this skill produces a wrong review: what it said, and what it should have said.
