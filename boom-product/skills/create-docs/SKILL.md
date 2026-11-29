---
name: create-docs
description: Turn a finished product specification into a durable docs folder - a brief PRD.md, a decisions.md table, and the further docs this project needs (data model, API routes, screens and features, architecture, topic docs) - after proposing a doc map and getting it approved. Use when the user says "create the docs", "turn this spec into docs", "write the PRD and docs from the spec", "set up the docs folder", or "split the specification into docs". Do NOT use to write or brainstorm the specification itself, to update existing docs after a code change (use boom-product:update-docs), to design a feature for an existing codebase (use boom-product:create-feature), or to write the implementation plan (use boom-product:create-plan).
argument-hint: "[path to the specification, optionally the docs folder]"
allowed-tools: Read Glob Grep Write Edit
---

# create-docs

Turn a specification into a docs folder that stands on its own. Afterwards the docs are the single description of the system: `/boom-product:create-plan` plans from them and `/boom-product:update-docs` keeps them true.

User input: $ARGUMENTS

## Standing rules

These hold through every phase.

1. **Docs say what code cannot.** Intent, reasons, contracts other systems rely on, invariants, lifecycles, limits. A passage that only restates what the code will say (a list of files, a function-by-function tour) rots first and helps least. Leave it out.
2. **The specification is the source.** Carry over what it decided, with the reasons. Do not invent requirements and do not quietly close a gap or pick a side where the spec contradicts itself: ask, or record an open question.
3. **Everything binding lands somewhere.** The docs must stand without the spec, because plans and later work are built from the docs alone. A rule, limit, contract, or decision that is in the spec and in no doc is lost to them.
4. **One fact, one home.** Each fact is stated in exactly one doc; every other doc links to that heading. Two copies drift, and `/boom-product:update-docs` then has to find both.
5. **Describe the system, not the project.** Present tense, as designed: "The service returns 202", never "we will return" or "draft 3 changed this". How the spec evolved belongs in `decisions.md` or nowhere.
6. **Brief.** A doc a person will not read to the end protects nothing. The PRD fits on about a page. The exception is recorded evidence (probes, measurements), which is carried over whole because decisions rest on its detail.

## Phase 0: Read the spec and the target

**Entry:** the skill was invoked.

1. **Find the specification.** Use the file the user named; otherwise the design settled earlier in this conversation. If it is still a sketch with the main decisions open, say so and stop.
2. **Read all of it.** A long spec is read in pages to its last line before anything is mapped. A doc map built from the first third drops the invariants and open items that sit at the end.
3. **Resolve the docs folder.** The one the user named, otherwise `docs/`. If it already holds Markdown files, list them and ask which applies: fold them in (read them as further input and rewrite them into the new set), replace them, write alongside them, or use another folder. Never overwrite existing docs without that answer. A doc that is kept must still pass the Phase 4 checks, so one that cites the spec's section numbers gets those references rewritten.
4. **Read the shape of the project:** back end, front end, both in one repo, or a library or CLI. Take it from the code, or from the spec when there is no code yet. The shape decides the folder layout in Phase 1.

**Exit:** the whole spec read, a safe target folder, the project shape known.

## Phase 1: Inventory and doc map

**Entry:** Phase 0 complete.

Read `${CLAUDE_SKILL_DIR}/references/doc-types.md` for the catalogue of doc types, when each earns its place, and the folder layout.

1. **Inventory.** One line per subsection of the spec, plus a line for each binding statement that sits outside its natural section (a decision made in passing, a limit stated in an example). It is the checklist for Phase 4. For a long spec, keep it in a scratch file outside the repo so it survives a long session.
2. **Collect the decisions.** For each: what was decided, the reason, the alternative rejected, the date, and anything it replaced. They come from the spec's own decisions list and from prose ("chosen over X because").
3. **Map.** Assign each inventory item to a doc. `PRD.md` and `decisions.md` are always on the map. Every other doc is there only because this spec has content for it. Add a topic doc when the spec has a body of material that fits none of the standard ones (a lifecycle, a retention policy, platform limits, measured evidence).
4. **Mark what is dropped.** Material that describes the spec's own history (draft numbers, review rounds, what was raised and not taken up) is not carried over, unless it holds a reason behind a decision. List what you drop and why.
5. **Find the contract gaps.** Public contracts and the data model are settled at this stage, because later plans treat them as given. Check each route for its response bodies and error codes, each identifier for its format, each enumerated list for its members, and each entity for its field types and lifecycle. Where one is open, do not fill it silently:
   - ask, or propose a value and mark it `proposed` for the approval in Phase 2;
   - if the spec leaves it open on purpose ("named in the first migration"), carry it as an open item and say what settles it.
6. **Give open and deferred items a home.** What the spec lists as open goes under "Open questions" in `PRD.md`, or in the doc it concerns with a link from there. What it defers to a later version goes under the PRD's out-of-scope list; a deferred item with real design notes gets a topic doc. Reported only in chat, these never reach the docs.

**Exit:** a doc map covering the whole inventory, a dropped list, and a list of gaps.

## Phase 2: Doc map approval

**Entry:** Phase 1 complete.

Show the map and wait:

```
Doc map -> <docs folder>

| File | Holds | From spec |
|------|-------|-----------|
| PRD.md | What it is, who for, scope, success | §1 |
| decisions.md | about <N> decisions | §3, Appendix B |
| ... | ... | ... |

Layout: <flat, or backend/ and frontend/, and why>
Outside docs/: <content that belongs in CLAUDE.md or elsewhere, which this skill does not write, or "nothing">
Dropped: <what and why, or "nothing">
Proposed to close gaps: <each proposal with the doc it lands in, or "none">
Questions for you: <what you need answered before or while writing, or "none">
Open in the spec: <items carried into the docs as open, or "none">
```

**Do not write any file before the user approves the map.** Moving a section between docs is free here and costly across ten written files. If the user changes the map, revise and show it again.

**Exit:** the user approved the map.

## Phase 3: Write the docs

**Entry:** map approved.

Read `${CLAUDE_SKILL_DIR}/references/templates.md` and follow the template for each doc type.

Write in this order, so that later docs can link to earlier ones:

1. `decisions.md`, so every decision has an ID the other docs can cite as `(D014)`.
2. `data-model.md` and the API or screen docs, the contracts everything else refers to.
3. Topic docs and `architecture.md`.
4. `PRD.md` last, linking to the rest.

Where drafts go wrong:

- **The PRD swallows the spec.** It states what the product is, who it is for, what is in and out of scope, and how success is recognised. Mechanisms, limits, and API detail live in the other docs.
- **A decision's reason is left behind.** Every row of `decisions.md` has a Why. A decision whose reason the spec never gave gets an open question, not an invented reason.
- **A fact is copied to make a doc "self-contained".** Link to its home heading instead (rule 4).
- **Proposed values lose their label.** Anything the user approved as `proposed` in Phase 2 and has not confirmed stays visibly marked in the doc and is listed again in the hand-off.

**Exit:** every file on the map exists.

## Phase 4: Verify and hand off

**Entry:** all docs written.

Check and fix:

1. Every inventory item is in a doc or on the dropped list.
2. No fact is stated in two docs. Where two passages give the same value, keep one and link.
3. Every relative link and every `(D0NN)` reference resolves.
4. `PRD.md` is about a page. `decisions.md` has one row per decision and no multi-line cells.
5. No doc refers to the specification, its section numbers, or this conversation.

Then report: the files written with one line each, what was dropped, open questions, anything still marked `proposed`, and any content that belongs outside `docs/` and was not written. Tell the user:

- the next step is `/boom-product:create-plan`, which plans from these docs;
- to keep the specification where it is for now: `/boom-product:create-plan` reads it alongside the docs to catch anything that did not make it across.

## Gotchas

- Mapping the spec before reading its last page drops appendices, invariants, and open items. Read to the end first.
- A spec's decisions table often hides decisions elsewhere in the prose ("chosen over X because..."). Collect those into `decisions.md` too.
- Section references like "§5.3" mean nothing to a reader who has only the docs. Replace each with a link to the doc heading that now holds the content.
- A PRD that lists every limit and status code is the spec again. If it runs past about 120 lines, move detail out.
- Filling a gap in a contract with a plausible value makes the docs look complete and hides a decision the user never made. Mark it `proposed` and surface it.
- Writing a doc for a type the spec has nothing to say about ("architecture.md: TBD") creates an empty file someone must maintain. Leave it off the map.

Add an entry here whenever this skill produces docs that needed correcting: what went wrong, and what to do instead.
