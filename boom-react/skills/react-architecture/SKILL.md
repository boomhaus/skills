---
name: react-architecture
description: "Structure React components so each one is easy to find, read, and change: one component per file (no inline components, no second component in a file, no render helpers that return JSX), where a new component's file goes, what to pass as props (fields and ids, not whole records), and when to leave out useMemo and useCallback. Use when creating, splitting, moving, or reviewing a React component, when adding a row, card, banner, empty state, or other sub-component to an existing one, or when a component file or its prop list is growing. Also use when the user says \"extract this component\", \"split this file\", \"where should this component live\", \"too many props\", \"prop drilling\", \"this component does everything\", \"should I useMemo this\", or asks for a structural review of React code. Do NOT use for data loading, Suspense, code splitting, or hydration (use boom-react:react-standards), for import style and barrel files (use boom-typescript:ts-imports if available), or for styling and design-system choices."
---

# React Architecture

Rules for how React components are split into files, where those files go, and how data reaches them.

An explicit project rule (a lint config, CLAUDE.md, or a convention the user states) overrides anything here. Existing code that breaks a rule is not a pattern to copy: follow the rule in the code you add, and leave the rest alone unless the task is to restructure it.

## One component per file

Every function that returns JSX is a component and gets its own file, named after it. This holds for small ones too: a list row, an empty state, a status badge. Do not put a second component in a file because it is short or private.

```tsx
// WRONG: defined inside another component. React sees a new component type on
// every render of ProjectList, so each card remounts and loses its state.
export const ProjectList = ({ projectIds }: ProjectListProps) => {
  const ProjectCard = ({ projectId }: { projectId: string }) => <li>{projectId}</li>

  return <ul>{projectIds.map((id) => <ProjectCard key={id} projectId={id} />)}</ul>
}
```

```tsx
// WRONG: a second component in the same file. The file no longer says what is
// in it, the card cannot be found by name, and the file grows by a component
// with every feature.
const ProjectCard = ({ projectId }: { projectId: string }) => <li>{projectId}</li>

export const ProjectList = ({ projectIds }: ProjectListProps) => (
  <ul>{projectIds.map((id) => <ProjectCard key={id} projectId={id} />)}</ul>
)
```

```tsx
// WRONG: a render helper. It is a component without a name: it reads anything
// in the parent's scope, so its inputs are invisible, and it cannot hold state.
export const ProjectList = ({ projectIds, isArchived }: ProjectListProps) => {
  const renderEmptyState = () => <p>{isArchived ? 'Nothing archived' : 'No projects yet'}</p>

  return projectIds.length === 0 ? renderEmptyState() : <ul>{/* ... */}</ul>
}
```

```tsx
// CORRECT
// ProjectList/ProjectList.tsx
import { ProjectCard } from './ProjectCard'
import { ProjectListEmptyState } from './ProjectListEmptyState'

export const ProjectList = ({ projectIds, isArchived }: ProjectListProps) =>
  projectIds.length === 0 ? (
    <ProjectListEmptyState isArchived={isArchived} />
  ) : (
    <ul>{projectIds.map((id) => <ProjectCard key={id} projectId={id} />)}</ul>
  )

// ProjectList/ProjectCard.tsx
export const ProjectCard = ({ projectId }: ProjectCardProps) => <li>{projectId}</li>

// ProjectList/ProjectListEmptyState.tsx
export const ProjectListEmptyState = ({ isArchived }: ProjectListEmptyStateProps) => (
  <p>{isArchived ? 'Nothing archived' : 'No projects yet'}</p>
)
```

What is not a second component: JSX returned inline from a `.map()` callback or a ternary in the parent's own render, a styled-component or class-variant definition (those are styles), a `memo()` or `forwardRef()` wrapper around the file's one component, and a context object declared next to its provider. Test and story files are exempt.

The rule says where a component goes once it exists. It does not ask for more components: a few lines of stateless JSX used in one place stay inline in the parent.

## Where the file goes

The path of a file says which component it belongs to.

- A component rendered by one parent lives in that parent's directory. So do the hooks and helpers only it uses.
- A component, hook, or helper used by several parents moves up to their closest common directory, and no higher.
- A component is a single file until it has a child component or a hook file of its own. Then it becomes a directory of the same name with the component file inside. A `useState` call is not a reason to make a hook file.

```
InvoiceList/
├── InvoiceList.tsx
├── useInvoiceFilters.ts        # used only by InvoiceList
├── InvoiceListEmptyState.tsx   # nothing of its own: a file
└── InvoiceRow/                 # has a child and a hook: a directory
    ├── InvoiceRow.tsx
    ├── InvoiceRowDetails.tsx
    └── useInvoiceRowExpanded.ts
```

Import a component from its own file (`./InvoiceRow/InvoiceRow`). Add an `index.ts` only if the project already uses them.

## Props: fields and ids, not records

Pass a component the fields it uses, not a large object of which it reads one or two. The prop list then says what the component depends on, it re-renders only when those values change, and a test can build its props by hand. A small value object that the component reads in full (an address, a money amount) can be passed whole.

When the project has a client store or query cache keyed by id (a Redux or Zustand selector, a TanStack Query key), pass the id down and let each component that needs the record read it there. Components in between pass only the id.

```tsx
// WRONG: the whole invoice travels through InvoiceRow so InvoiceRowDetails can
// read two fields. Every change to any invoice field re-renders the chain.
<InvoiceRow invoice={invoice} />
// in InvoiceRow
<InvoiceRowDetails invoice={invoice} />
```

```tsx
// CORRECT: the id travels; each component reads the record where it shows it.
<InvoiceRow invoiceId={invoiceId} />
// in InvoiceRow: one read, then plain fields
const { number, dueDate } = useInvoice(invoiceId)
<InvoiceRowDetails invoiceId={invoiceId} />
```

A list that filters, sorts, or totals on record fields has to read the records. Do that in the list or its hook, and still pass only ids down.

This needs a keyed source to read from. Where there is none (a Server Component, data a parent fetched once and did not cache), pass the fields, and do not add a store or a context to make the id pattern possible.

## Memoization

Before writing `useMemo`, `useCallback`, or `memo()`, check whether the project runs React Compiler: `babel-plugin-react-compiler` in the build config, `reactCompiler: true` in `next.config`, or a `"use memo"` directive. If the code you are writing is compiled, add none of them. The compiler already memoizes, and a hand-written memo it cannot preserve fails the `react-hooks/preserve-manual-memoization` lint rule. Leave memoization that is already there unless asked to remove it.

Without the compiler, memoize only for a reason you can name: a calculation that is expensive, or a value whose identity a memoized child or an effect depends on.

## Using it in a review

- Report violations in the lines the change adds or moves. Mention older ones in a file the change touches in one line at most, and do not ask for untouched code to be restructured.
- Give the fix as the file to create and what moves into it.
- These are structure findings. They rank below bugs.

## Gotchas

- Wrapping a filter and sort in `useMemo` out of habit in a project that runs React Compiler. Read the build config before the first hook; with the compiler on, write the plain expression.
- Building a list or map of functions that return JSX (`rules: Array<(state) => ReactNode>`, `renderers[kind]()`) in a helper file. Those are render helpers. Have the functions return an id or plain data, and render it in a component.
- Passing a whole record to a list row (`<InvoiceRow invoice={invoice} />`) when the store already has a hook that reads one record by id. Pass the id and call that hook in the row.
- Calling the by-id hook once per field (`useInvoice(id).number`, then `useInvoice(id).dueDate`). Call it once and destructure.
- Putting a new generic-looking component (a panel, a stat tile, an address block) in the shared `ui/` directory when one feature renders it. Keep it with that feature; it moves up when a second one needs it.
- Extracting every fragment once the one-component rule is in mind: an empty state that is one `<p>`, a list item of three spans. Those stay inline.
Add an entry here whenever this skill produces a wrong result: what was written, and what it should have been.
