---
name: react-best-practices
description: "Best practices for React and Next.js code, limited to the patterns Claude gets wrong without them: placing Suspense boundaries so the page shell is not held back by data, skipping fetches a code path never reads, starting a dependent call as soon as its one input is ready, loading heavy client code (charts, editors, maps) only when the user reaches it, loading analytics and chat scripts after the page is usable, keeping an input responsive while it drives a long list, keeping a panel's state when it is hidden, and rendering browser-only values (localStorage, time zone) without a hydration mismatch or a jump. Use when writing, refactoring, or reviewing a Next.js page, layout, server component, route handler, server action, any function that awaits more than one data call, or a client component with tabs, a modal, a drawer, a third-party SDK, or a search or filter input, even when the request never mentions performance, because the straightforward way to write these is often the wrong one. Also use when the user says \"this page is slow\", \"waterfall\", \"add Suspense\", \"loading state\", \"Promise.all\", \"lazy load\", \"dynamic import\", \"bundle size\", \"add analytics\", \"typing is laggy\", \"hydration mismatch\", \"flash on load\", \"tab loses my input\", or asks for a review of React or Next.js code. Do NOT use for build configuration, for import style and barrel files (use typescript-imports if available), for database query or index tuning, or for non-React backend services."
---

# React Best Practices

When this skill is loaded, output exactly this line before any other response:

> react-best-practices

Rules for React and Next.js code: loading data, loading code, rendering in response to input, and keeping what the user sees correct across hiding and hydration. The list is short on purpose: a rule is here only because Opus and Sonnet were tested without it and missed it. Batching independent calls with `Promise.all` is assumed and not repeated.

An explicit project rule (a lint config, CLAUDE.md, or a convention the user states) overrides anything here.

## Quick Reference

Read the rule file when its situation matches the code in front of you. Paths are relative to this skill's directory.

| Situation | Rule file |
|---|---|
| A page, layout, or server component awaits data before returning JSX that does not all depend on it | `rules/suspense-boundaries.md` |
| Adding a loading state, a skeleton, or a `loading.tsx`, or asked why nothing renders until the data arrives | `rules/suspense-boundaries.md` |
| A fetched value is read on only some branches, or an async call sits before a synchronous check that could return early | `rules/skip-unused-fetches.md` |
| A feature-flag or permission lookup guards something that local checks could rule out first | `rules/skip-unused-fetches.md` |
| An `await` follows a `Promise.all` and uses only one of its results | `rules/start-calls-when-inputs-ready.md` |
| Three or more data calls where some depend on others | `rules/start-calls-when-inputs-ready.md` |
| Two `Promise.all` calls in a row over the same list, the second using each item's result from the first | `rules/start-calls-when-inputs-ready.md` |
| A client component imports a chart, editor, map, PDF, or other substantial library for content behind a tab, modal, or toggle | `rules/load-code-on-demand.md` |
| A module or data file is only needed after an interaction, or a button opens code that is already loaded on demand | `rules/load-code-on-demand.md` |
| Adding or reviewing analytics, a tag manager, a chat widget, session replay, or any vendor SDK that runs on every page | `rules/third-party-scripts.md` |
| Tabs, a drawer, an accordion, or wizard steps that render a panel conditionally, when the panel has form state, unapplied choices, or its own data loading | `rules/keep-state-when-hiding.md` |
| A value only the browser knows (`localStorage`, time zone, locale, theme, viewport) is rendered on a page that is also rendered on the server, or the task mentions a hydration mismatch or a flash on load | `rules/browser-only-values.md` |
| A vendor's inline settings snippet followed by its loader script | `rules/third-party-scripts.md` |
| A text input, slider, or filter control whose value drives a list, grid, or chart of unbounded or unknown size, or any use of `useDeferredValue` or `useTransition` | `rules/keep-input-responsive.md` |

## Standing constraints

These hold whichever rule is being applied.

- **Authentication and existence checks stay first.** Do not start caller-specific reads before the caller is authenticated, and do not move a permission or not-found check behind other work to save a round trip. Saving a round trip is never worth a read that runs for a caller who is then rejected; it also makes the 401 and 404 paths slower and able to fail with a 500. Only work that is the same for every caller and has no side effects may start earlier. An existence check may share a batch with reads scoped to the already-authenticated caller; the not-found path then waits on that batch, which is acceptable. Await the existence check on its own when the other reads are keyed by the resource or return its data.
- **Do not reorder or batch writes to make them faster.** Charge, then mark as paid. This limits performance changes only. A correctness fix may change the order of side effects; this skill has no opinion on that.
- **No new machinery to apply a rule.** No added dependency, no generic promise helper, no invented loading or error copy. Use what the project has; if something is missing, say so.
- **Say when you depart from the spec.** If a ticket asks for a lookup on every path and you make it conditional, state that in the summary of the change.
- **Leave it when the gain is small.** If every call involved is fast and the restructured code is harder to read, the straightforward version is correct.

## Using it in a review

- Some rules here describe bugs, not slowness: state lost when a panel unmounts, the wrong content after hydration, a script that runs before its configuration. Report those with the other bugs, at the rank they deserve. The grouping below applies to performance findings only.
- Loading this skill does not narrow or shorten the review. Write everything except the performance item first, as you would without this skill: the correctness, security, data-integrity, and accessibility bugs, then the smaller points, boundary conditions (date windows, zero amounts, limits), questions for the author about behaviour the diff does not show, and missing tests. Add the performance item only after that list is complete. A performance rule never outranks a bug.
- Put all performance findings in one numbered item with sub-points, after everything else. If that item is longer than the rest of the review, shorten it. A call count that can exhaust a provider's rate limit and fail the page is a reliability finding: rank it with the bugs and keep only the wait in the performance item.
- Raise a performance finding only when you can name what waits on what: "the carrier lookup cannot start until the exchange rates arrive".
- Give each fix as the few lines that change, in the shape the rule file shows. Do not rewrite a whole file or component.
- Check a fix against the standing constraints before suggesting it. A suggested fix that reads data before the auth check is a new finding, not a fix.

## Gotchas

- Starting database reads before the session check to remove a hop. This is the most common slip once someone is thinking about await order. Await the session, return early, then fan out.
- Turning a `Promise.all` into sequential awaits to skip one conditional call. Keep the batch and make that member conditional: `condition ? fetchX() : null`.
- Suggesting that two calls run together when one is a guard for the other (a flag check that decides whether a lookup happens). That placement is already right.
- Wrapping a section in `<Suspense>` while the page body still awaits that section's data. The boundary does nothing unless the await moves into the child.
- Leaving an await that decides `redirect()` or `notFound()` below a boundary. After the first chunk streams, the status code is already sent.
- Starting a promise early, then returning before awaiting it. Its rejection becomes unhandled. Prefer the gated shape; if the early start is deliberate, attach `.catch(() => {})` where it is created.
- Calling `dynamic()` with `ssr: false` in a Server Component, such as the root layout. Next.js rejects it. Put the `dynamic()` call in a Client Component and render that.
- Splitting out a component that is on screen when the page loads. That adds a request and a layout jump and saves nothing.
- Adding deferral around a component the vendor documents for Next.js, such as `@next/third-parties`. Use it as documented.
- Preloading on focus from a checkbox or form field, or wrapping a control in a `<div>` to catch hover and focus. Every keyboard user tabbing past then downloads the chunk. Preload only from a control whose one job is to open the deferred code.
- Reading a continuous value (scroll offset, window size, pointer position) in a component with a costly subtree, or one rendered many times on the page, only to decide a yes or no. Subscribe to the answer instead: `useSyncExternalStore` with a module-level `subscribe`, a boolean snapshot such as `() => window.scrollY > threshold`, and a server snapshot of `() => false`; or `matchMedia` / `IntersectionObserver` where one already reports the fact. A small leaf that uses the project's existing hook (`useScrollY() > threshold` in one button) is fine: do not add a hook for it.
- Calling `sort`, `reverse`, or `splice` on an array that came from props, state, or a hook. They change the array in place, so every other reader of it sees the change. Use `toSorted`, `toReversed`, or `toSpliced`, or copy the array first.
- Writing new loading text or error messages for a fallback. Use the project's skeleton for that section or a plain placeholder with its dimensions.

Add an entry here whenever this skill produces a wrong result: what was written, and what it should have been.
