---
name: update-docs
description: Bring a project's docs folder back in line with a code change. Cheap docs-reader agents read every doc in size-limited batches and report the passages the change made stale, incomplete, or contradicted; this skill then fixes the clear ones and reports the ones that need a decision. Use when asked to "run update-docs", "update the docs for this change", "check the docs against this change", "which docs does this change affect", or "find stale docs". Also runs in report-only mode against a proposed change that is not implemented yet. Do NOT use it to write new docs from a specification (use boom-product:create-docs), to review doc quality, or for CLAUDE.md and AGENTS.md files.
argument-hint: "[what changed, optionally the docs folder, optionally \"report only\"]"
disable-model-invocation: false
allowed-tools: Read Grep Edit
---

# update-docs

Find the doc passages a change affects without reading the docs in this context, then fix the clear ones. A script packs the docs into batches, one `docs-reader` agent (Haiku) reads each batch in full, and you verify, merge, edit, and report.

**Standing rules, in force through every phase:**

- **Do not read the docs yourself to find passages.** Paying a cheaper model to do that reading is the whole purpose. You read only the cited lines you verify or edit.
- **Every file is read by an agent, every time.** No pre-filtering by filename or keyword; narrative docs describe behaviour without naming the code.
- **Edit only what the change settles.** A passage the change plainly made wrong or incomplete gets fixed. A passage where the doc might be right and the code wrong is reported and left alone.
- **A clean result is "nothing found", not "docs are current".** Always report coverage.

## Input

$ARGUMENTS

## Phase 0: Mode and brief

**Mode.** Pick one and say which at the top of the report.

| Mode | When | Edits docs |
|---|---|---|
| `apply` (default) | The change exists in the working tree or in commits | Yes, per Phase 4 |
| `report` | The input says "report only", or the change is proposed and not implemented (for example a call from `/boom-product:create-feature`) | Never |

**Brief.** The brief is the only thing the agents know about the change, so its quality caps the result.

In `apply` mode, build it from the actual diff (`git diff` against the relevant base, plus the conversation), not from what a plan said would change. A column added in passing that the plan never mentioned is in the diff and nowhere else. In `report` mode, build it from the proposal.

```
Change: <one or two sentences>
Before -> after:
- <behaviour, value, name, or step as it was> -> <as it is now>
Files touched: <repo-relative paths>
Terms: <identifiers: functions, routes, tables, columns, config keys>
Concepts: <the same things in the words a narrative doc would use, e.g. "retry limit", "upload size cap">
```

`Concepts` matters as much as `Terms`: a doc that says "the worker gives up after three attempts" contains no identifier.

**Gate:** the brief needs at least one concrete `Before -> after` line or one added, renamed, moved, or removed name. If you cannot write one, stop and ask what changed. Do not dispatch agents on a brief like "refactored the job code".

Resolve the docs folder: the one named in the input, otherwise `docs/`. If it does not exist, ask where the docs live.

## Phase 1: Batch

Run the bundled script from the repo root:

```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/batch_docs.py" docs --budget 40000
```

| Helper | Does |
|---|---|
| `scripts/batch_docs.py [ROOT ...] [--budget TOKENS]` | Lists every `.md` file under the root(s) with an estimated token size and packs them into batches: same folder together, a file over the budget alone. Prints JSON. |

Then:

| Result | Action |
|---|---|
| `total_files` is 0 | Report that the folder has no Markdown docs and stop |
| 1 to 8 batches | Continue to Phase 2 |
| More than 8 batches | Tell the user the batch count and `total_tokens_est`, and ask before launching |
| `skipped` is non-empty | Carry the list into the final report |

Keep the budget at 40000 unless the user sets another. **Never go above 70000:** Haiku 5.5 charges five times as much for any request whose prompt exceeds 100,000 tokens, and an agent's prompt is its instructions plus the brief plus everything it has read so far.

## Phase 2: Dispatch

Launch one `boom-product:docs-reader` agent per batch, **all in a single message** so they run in parallel. Give every agent the identical brief and its own file list, in exactly this form:

```
<brief>
<the brief from Phase 0, unchanged>
</brief>
<files>
docs/data-model.md
docs/api/upload.md
</files>
```

Add nothing else to the prompt. Do not give an agent hints about which files look relevant.

## Phase 3: Verify and merge

Each agent returns one JSON object with `files_read`, `files_unreadable`, `findings`, and `residual_risks`.

1. **Coverage.** Compare each batch's file list with that agent's `files_read`. For any file missing from it (or an agent that returned an error or non-JSON), dispatch one more `docs-reader` for just those files. If a file is still unread after that, list it as not checked.
2. **Verify each finding.** Grep the cited file for the `evidence` string as a fixed string.
   - Found: keep the finding and take the line number from the Grep result, not from the agent.
   - Not found: Read about 20 lines around the cited `location`. If the passage is there in other words, keep the finding with the real text. Otherwise drop it and count it as unverified.
3. **Judge.** You know the change better than the agents did. Drop a verified finding only when the passage is plainly still true after the change, and count it as dismissed.
4. **Merge.** Combine findings across agents, remove exact duplicates, and group by file.

## Phase 4: Apply

Skip this phase in `report` mode.

| Finding | Action |
|---|---|
| `stale`, and the brief states the new value, name, or flow | Edit the passage to say what is now true |
| `incomplete`, and the brief names the missing item | Add the item in the list's or table's existing form |
| `stale` or `incomplete`, but the brief does not settle the new text | Report under "Left for you" |
| `conflict` | Report. Never edit. |
| Any finding in `decisions.md` or `PRD.md` | Report. Never edit. |
| Residual risk, or a finding kept after its quote failed to match | Report. Never edit. |

`decisions.md` is append-only: a decision the change overturns needs a new superseding row that the user approves, not a rewritten one. `PRD.md` states intent: when code contradicts it, the code may be the thing that is wrong.

When editing:

- Read the passage and a few lines either side first, then change the fewest words that make it true. Keep the doc's voice, tense, and formatting.
- Do not improve, restructure, or extend anything the finding did not cite.
- Do not add "updated on" notes or history; the doc says what is true now.

## Phase 5: Report

````
## Docs update: <one-line change summary>

**Mode:** apply · **Coverage:** <N> files read in <B> batches · <U> not checked · <S> skipped

### Updated
- `docs/job-lifecycle.md:41` -- "three times" -> "five times"

### Left for you
- `docs/api/upload.md:88` -- "| 413 | File too large |"
  The change adds a response the brief does not fully describe. Add the row once its body is settled.

### Conflicts to decide
- `docs/PRD.md:120` -- "Jobs must never be retried more than three times."
  The change contradicts this requirement. Decide whether the doc or the change is right.

### Not confirmed
- <residual risks worth a human look, one line each>

Dropped: <X> unverified, <Y> dismissed. Not checked: <paths, or "none">. Skipped: <paths and reasons, or "none">.
````

In `report` mode, replace "Updated" and "Left for you" with "Needs updating" (`stale`) and "Possibly incomplete" (`incomplete`), each entry giving the quoted line and what must change. Omit a section that has no entries. With no findings at all, say "No affected passages found" and still give the mode and coverage line.

## Gotchas

- Agent line numbers drift by a few lines. Trust the quoted text; take the line from your own Grep.
- A thin brief returns nothing and looks like a clean result. If every agent reports zero findings and the brief had no `Concepts` line, say so in the report.
- Reading the docs here "to double-check" silently turns this back into the expensive version. Verify only cited passages.
- A brief written from the plan misses what the implementation changed on the way. In `apply` mode, read the diff.
- Rewriting the PRD or a decision row to match the code erases the one signal that the implementation drifted. Report those.
- The token sizes are estimates from file size. Do not treat `tokens_est` as exact when deciding how close to the 70000 ceiling to go.

Add an entry here whenever this skill misses a stale passage, edits one wrongly, or reports a wrong one: what happened, and what to do instead.
