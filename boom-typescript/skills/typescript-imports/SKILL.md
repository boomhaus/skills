---
name: typescript-imports
description: "Governs how TypeScript modules export and import -- named exports instead of default exports, barrel (index.ts) files only at package entry points, and import paths (relative, `#` subpath imports, aliases, cross-package). Use on ANY task that creates, moves, renames, or splits a .ts or .tsx file or adds a directory, even when the request never mentions imports, because every new file needs an export form and every new folder tempts an index.ts. Use it when reviewing TypeScript code too. Load it alongside typescript-standards, not instead of it. Also use when the user says \"export default\", \"add an index.ts\", \"re-export\", \"barrel file\", \"set up path aliases\", \"@/ imports\", \"clean up these ../../ imports\", \"convert to named exports\", or asks about a circular dependency, a bundle that is not tree-shaken, or importing from another package's src. Do NOT use for import sorting or ordering, `import type` questions (use typescript-standards), edits inside an existing file that add no export or import, ESM/CommonJS interop errors, or non-TypeScript languages."
---

# TypeScript Imports and Exports

When this skill is loaded, output exactly this line before any other response:

> typescript-imports

How a TypeScript module exposes what it defines and how other modules reach it: export form, barrel (`index.ts`) files, and import paths. This skill is the single source for these rules; `/boom-typescript:typescript-standards` and `/boom-typescript:typescript-architecture` defer to it. Type-only imports (`import type`) belong to `typescript-standards`. Import order and grouping belong to the linter.

An explicit project rule (a lint config, CLAUDE.md, or a convention the user states) overrides anything here.

Code blocks are labelled in prose. A block is correct unless it is labelled **Wrong**.

## Quick Reference

| Situation | Do |
|---|---|
| Exporting anything | Named export, declared where the value is defined |
| A framework or tool loads the file and reads its default export | Default export, in that file only |
| Many exports of one module wanted under one name | `import * as dateUtils from './dateUtils'` at the import site |
| New directory inside a package | No `index.ts`. Import each file by its path |
| Package's public interface | One barrel at each entry point declared in `package.json` |
| Importing within the same package | Relative path. Two or more `../` and the package declares a `#` subpath import: use that |
| Importing from another package | The package name and its declared entry points, never a path into its source |

## Named exports only

A default export has no name of its own, so every importer picks one. The same value ends up under several names, and a search or a rename for it misses some of them. A named export has one name everywhere, and the editor's rename and auto-import follow it.

**Wrong:**

```ts
// formatAmount.ts
export default function formatAmount(value: bigint, decimals: number): string { ... }

// Elsewhere, the same function under two names:
import formatAmount from './formatAmount';
import toDisplay from '../utils/formatAmount';
```

**Correct:**

```ts
// formatAmount.ts
export function formatAmount(value: bigint, decimals: number): string { ... }

import { formatAmount } from './formatAmount';
```

This holds for React components, classes, constants, and types alike. Related forms that reintroduce the same problem:

- **An object of functions as the single export** (`export const dateUtils = { parse, format }`). Bundlers cannot drop the unused members. Export each function by name. An importer that wants the grouping writes `import * as dateUtils from './dateUtils'`, which keeps the names and still tree-shakes.
- **A default re-export** (`export { default } from './Button'`, `export { default as Button } from './Button'`). Fix the source module to use a named export.
- **Both a named and a default export of the same value.** Keep the named one.

### When a default export is required

Some files are loaded by a framework or tool that reads the default export: file-based routes and layouts, tool config files (`vite.config.ts`, `eslint.config.ts`, and similar), Storybook story meta, worker and serverless entry modules. Use a default export there, because the loader accepts nothing else. Keep it to that file: the logic it uses lives in named-export modules.

Importing a default export that a third-party library ships (`import react from '@vitejs/plugin-react'`) is fine. Bind it to the name the library documents.

`React.lazy` and other dynamic-import helpers expect a default export, but that does not justify adding one to the component. Adapt at the call site:

```tsx
const Settings = lazy(() =>
    import('./Settings').then(module => ({ default: module.Settings })),
);
```

## Barrel files

A barrel is a file, usually `index.ts`, that only re-exports from other files.

**A barrel belongs at a package entry point and nowhere else.** There it defines the public interface: what the entry `index.ts` re-exports is what other packages may use. A package that nothing imports -- a standalone application, or an app package in a monorepo with no `exports` or `main` -- has no entry point of this kind, so it has no barrels.

**Do not create an `index.ts` inside a package to re-export a directory.** Importing one name through such a barrel loads every module it lists. That produces import cycles that only fail at runtime (a value is `undefined` at module load), keeps unused code in the bundle, and makes "who uses this file" unanswerable by path.

**Wrong** -- a new feature directory gets a barrel by habit:

```ts
// features/accounts/index.ts
export * from './AccountList';
export * from './useAccounts';
export * from './accountUtils';

// features/dashboard/Dashboard.tsx
import { AccountList, useAccounts } from '../accounts';
```

**Correct** -- no `index.ts`. Each import names the defining module:

```ts
// features/dashboard/Dashboard.tsx
import { AccountList } from '../accounts/AccountList';
import { useAccounts } from '../accounts/useAccounts';
```

Name a file after what it contains (`AccountList.tsx`, `accountUtils.ts`), not `index.ts` or `index.tsx`. An editor full of `index.ts` tabs and stack traces naming `index.ts` say nothing. The exceptions are files a tool requires to be named `index`: a router's index route, or a generated registry.

If a directory seems to need its own public interface, that is a sign it is a separate unit. In a monorepo, propose extracting it into its own package, where a barrel is correct. Do not extract it without the user agreeing.

## Import paths

Within a package, import by relative path:

```ts
import { useAccounts } from '../accounts/useAccounts';
```

Where the package's own `package.json` declares a Node [subpath import](https://nodejs.org/api/packages.html#subpath-imports), use it in place of any path with two or more `../`. Same-directory and one-level-up imports stay relative:

```json
{ "imports": { "#src/*": "./src/*" } }
```

```ts
import { useAccounts } from '#src/features/accounts/useAccounts';
```

A `#` specifier resolves only inside the package that declares it, so it cannot reach into another package. It is declared once in `package.json` and read from there by Node, TypeScript, and bundlers, instead of once per tool.

Write specifiers the way the surrounding code does: with a `.js` extension where the project's `moduleResolution` is `node16` or `nodenext`, without one under `bundler`.

- **Check `package.json` before writing a `#` import.** If the package has no `imports` field, the import does not resolve. Use a relative path.
- **Adding the `imports` field changes resolution for every tool in the package.** When the user asks for shorter paths or an alias, that is the go-ahead: add it. Otherwise propose it and leave the decision to them. Before adding it, confirm that tsconfig `moduleResolution` is `node16`, `nodenext`, or `bundler` (TypeScript ignores `imports` under the older modes) and that the package's bundler and test runner resolve subpath imports in the installed versions. If one does not, say so instead of adding a second alias mechanism to cover for it.
- **Do not add an alias through tsconfig `paths` or bundler config** (`@/`, `~/`, `@app/`), including when the user asks for `@/` by name: offer the `#` subpath import and explain the difference. Such an alias exists only in the tool that declares it, so it has to be repeated for the compiler, the bundler, the test runner, and the linter, and the copies drift. Where a project already uses one, keep using it; do not add a second.
- **Do not import a package by its own name from inside itself.** That goes through the entry barrel and creates a cycle.
- **Across packages, import from the package name and its declared entry points** (`@scope/ui`, `@scope/ui/mocks`). A path into another package's `src/` or build output bypasses its public interface and breaks when its files move.

## Existing code

- Write new modules to these rules even when the surrounding code does not follow them, unless the project plainly standardizes on the opposite. Then follow the project and say so.
- When editing for another reason, do not convert existing default exports or remove existing barrels. Each conversion touches every importer and buries the real change. Do it only when asked.
- When adding a file to a directory that already has an internal barrel, import the new file by its own path and do not add it to the barrel, unless existing importers can only reach the directory through it.
- When asked to remove a barrel or convert default exports, update every importer in the same change and run the type checker. Search for dynamic `import()` calls and string references (mocks such as `vi.mock('./path')`, lazy routes) as well: the compiler does not check those.
- In a review, report a new default export, a new internal barrel, a new alias, or a deep import into another package as findings. Pre-existing ones are one note, not a finding per file.

## Gotchas

- Creating a directory does not call for an `index.ts`. This is the most common slip: a new `components/Foo/` gets `index.ts` re-exporting `Foo.tsx`. Write `Foo.tsx` and import it by path.
- Component generators and older examples end files with `export default Foo`. Write `export function Foo` or `export const Foo`.
- A `#src/...` or `@/...` import copied from another package or project fails unless this package declares it. Check before using it.
- `export * from` at a package entry point publishes every name the module has, including helpers meant to stay internal. List the public names explicitly when the module also exports internals.
- A default export required by a framework is not a violation. Do not "fix" a route, config, or story file, and do not flag it in review.
- Mock paths are strings. After moving a module or deleting a barrel, `vi.mock` / `jest.mock` calls that still name the old path silently stop mocking.
- Do not justify these rules by claiming default exports cannot be tree-shaken. They can. The cost of a default export is naming; the tree-shaking cost comes from object exports and barrels.

Add an entry here whenever this skill produces a wrong import or export: what was written, and what it should have been.
