# Keep an input responsive when it drives a slow render

When a text box, slider, or filter control drives the rendering of a list, grid, or chart, every keystroke re-renders that output before the input can show the next character. With a few dozen items nobody notices. With a list whose size you do not control, typing stutters.

Apply this when the output can run to hundreds of items or its size is not under your control: search results, a catalogue, rows from an API, a log capped at a few hundred rows, anything ranked or filtered per keystroke. Skip it for a short list such as a few dozen options.

## Defer the value, and memoise what consumes it

Keep the input on the live state. Feed the slow part from a deferred copy.

**Wrong**: ranking and the list render run on every keystroke.

```tsx
const [query, setQuery] = useState('')
const ranked = useMemo(() => rankTerms(terms, query), [terms, query])

return (
  <>
    <input value={query} onChange={(event) => setQuery(event.target.value)} />
    <ResultList items={ranked} />
  </>
)
```

**Correct**: the input updates at once; the list catches up when React has time.

```tsx
const [query, setQuery] = useState('')
const deferredQuery = useDeferredValue(query)
const ranked = useMemo(() => rankTerms(terms, deferredQuery), [terms, deferredQuery])
const isStale = query !== deferredQuery

return (
  <>
    <input value={query} onChange={(event) => setQuery(event.target.value)} />
    <div aria-busy={isStale}>
      <ResultList items={ranked} />
    </div>
  </>
)

const ResultList = memo(function ResultList({ items }: { items: readonly Term[] }) {
  // ...
})
```

Two things make this work, and leaving out either one makes the deferral pointless:

- **The consumer is wrapped in `memo`** (or the project runs the React Compiler). Without it the list re-renders on the urgent render too, with the old props, and nothing is saved.
- **The consumer receives only deferred values.** A prop that changes on every keystroke, such as the live query for highlighting, defeats the memo. Pass the deferred query for that as well.

## Keep everything derived from the results on the same deferred value

The active option, the result count, the "no results" message, the id used for `aria-activedescendant`, and what Enter selects must all be computed from the same deferred result. Mixing live and deferred values lets Enter pick an item the user cannot see yet. Use `isStale` to show that the list is catching up; do not hide the stale list. `aria-busy` is not visible: also apply the project's pending style (dimming is usual), and if the project has none, say so instead of inventing a class. While the list is stale, Enter acts on the list on screen, which may belong to the previous text; state that in the summary of the change.

## Transitions are for updates that are not an input's value

Never set a controlled input's value inside `startTransition`: the field would lag behind the keyboard. `useTransition` fits an update the user triggers once and then waits for, such as switching a tab, applying a set of filters, or changing a sort order. It also gives you `isPending` for the indicator.

For a slider that drives a grid, the slider's own value stays in ordinary state and the grid reads a deferred copy, exactly as above.

## What this does not replace

Deferring is about rendering cost. A network request per keystroke still needs its own handling (the data library's deduplication, or a debounce). If the list is long enough that rendering it once is slow, it needs virtualising; deferral only stops it blocking the input.

## When not to apply

- The list is short: a few dozen items at most.
- The output must stay in step with each keystroke, such as a validation message under the field.

In a review, raise this when an input's live value flows straight into a list that can run to hundreds of items, or when a deferred value is passed to a component that is not memoised.
