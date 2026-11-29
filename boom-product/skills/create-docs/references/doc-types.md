# Doc Types and Folder Layout

The catalogue `create-docs` maps a specification onto. `PRD.md` and `decisions.md` are always written. Every other type is written only when the specification has content for it.

## Catalogue

| Doc | Holds | Include when |
|---|---|---|
| `PRD.md` | What the product is, who it is for, principles, scope in and out, success criteria, a one-screen map of the surface | Always |
| `decisions.md` | One table row per decision: what, why, what was rejected, when to revisit | Always |
| `architecture.md` | Components, what each is responsible for, how data and control move between them, the boundaries that must hold | The system has more than one component or package |
| `data-model.md` | Entities with purpose, fields, lifecycle, relationships, and invariants | The system stores data |
| `api/conventions.md` | What every route shares: auth, ID formats, the error code table, body limits, repeat-safety | Two or more route groups share such rules |
| `api/<route-group>.md` | One file per group of routes: request, responses, errors, auth, repeat-safety | The system exposes an HTTP or RPC API |
| `screens.md` | The route and screen map as one table, plus navigation rules | The system has a user interface |
| `features/<area>.md` | Behaviour of one product area in the present tense: what the user can do and what the system does in response | The system has a user interface, or behaviour a user would describe by area |
| `<topic>.md` | A body of rules that cuts across the others: a lifecycle, retention and deletion, limits and quotas, security invariants, deployment | The spec has such a body of material |
| `invariants.md` | The statements that must always hold, one line each, as an index: every line links to the heading that owns the rule | The spec lists invariants. The owning doc states the rule; this file only points. |
| `deployment.md`, `testing.md` | How the system is deployed and what the test strategy guarantees, where the spec fixes them | The spec decides these. Commands an agent needs every session go to CLAUDE.md instead. |
| `evidence.md` | Measurements and probes that decisions rest on, dated, with what each does not show. Carried over whole, not condensed. | The spec records experiments or measured platform behaviour |

Choosing between a topic doc and a section of another doc: a topic gets its own file when two or more other docs need to link to it, or when it runs past about a screen.

## What does not become a doc

- Per-feature specification files with a status and acceptance criteria. Those are plan steps and belong to `/boom-product:create-plan`. `features/<area>.md` describes behaviour by area, not work by ticket.
- A file-by-file or function-by-function description of the code.
- The specification's own history: draft numbers, review rounds, items raised and not taken up. A reason that came out of a review goes into the Why of the decision it shaped.
- Setup instructions an agent needs every session. Those belong in CLAUDE.md or AGENTS.md.

## Folder layout

A repo that is one side only stays flat:

```
docs/
  PRD.md
  decisions.md
  architecture.md
  data-model.md
  <topic>.md
  evidence.md
  api/<route-group>.md      back end
  screens.md                front end
  features/<area>.md        front end
```

A repo that holds both a back end and a front end keeps the shared docs at the top and splits the rest:

```
docs/
  PRD.md
  decisions.md
  architecture.md
  data-model.md
  <topic>.md
  evidence.md
  backend/api/<route-group>.md
  frontend/screens.md
  frontend/features/<area>.md
```

File names are lowercase with hyphens, except `PRD.md`. Group routes by resource or by the job they do for a caller (`uploads.md`, `jobs.md`), not one file per route, unless a single route's description runs past a screen.

`/boom-product:update-docs` reads every file in this folder on each run and keeps files from the same folder in the same batch. Many small files in one folder are fine; one file past roughly 100 KB gets a reading agent to itself, so split a doc before it reaches that size.
