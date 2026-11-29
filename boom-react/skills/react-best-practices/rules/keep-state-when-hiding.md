# Hiding a panel must not throw away what the user did in it

`{tab === 'notes' && <NotesPanel />}` unmounts the panel when the user switches away. Everything the panel kept in its own state goes with it: a half-written draft, choices not yet applied, an expanded row, the scroll position, and data it loaded on mount, which is fetched again on return. The same happens with drawers, accordions, wizard steps, and a filter drawer that closes.

First decide whether the panel holds anything the user would expect to find again. If it holds nothing (a read-only view fed by props), conditional rendering is correct and cheaper. If it does, pick one of these.

| Approach | Keeps | Cost |
|---|---|---|
| Keep it mounted and hide it with the `hidden` attribute | State and DOM. Effects keep running | Hidden panels still render and keep their subscriptions. Mount each panel on first visit if they are costly |
| `<Activity mode={isVisible ? 'visible' : 'hidden'}>` (React 19.2 or later) | State and DOM | Effects are cleaned up while hidden and run again when shown, so a fetch inside an effect repeats. Check the installed React version first |
| Lift the state to the parent, the URL, or the form library | Only what you lift | More wiring. Right when the value matters outside the panel anyway, such as a draft the parent submits |

**Wrong**: switching to another tab and back clears the note the user was typing.

```tsx
{tab === 'scorecard' && <ScorecardPanel candidateId={candidateId} />}
{tab === 'emails' && <EmailsPanel candidateId={candidateId} />}
```

**Correct**: each panel mounts the first time it is opened and is hidden afterwards. The wrapper is always rendered, so every tab's `aria-controls` has a target.

```tsx
const [visited, setVisited] = useState<ReadonlySet<TabId>>(() => new Set([initialTab]))

function selectTab(next: TabId) {
  setTab(next)
  setVisited((previous) => new Set(previous).add(next))
}

{TABS.map(({ id, Panel }) => (
  <div key={id} role="tabpanel" id={`panel-${id}`} aria-labelledby={`tab-${id}`} hidden={id !== tab}>
    {visited.has(id) ? <Panel candidateId={candidateId} /> : null}
  </div>
))}
```

## Details that matter

- A `display` rule on the same element overrides `hidden`. Put `hidden` on a wrapper that has no `display` of its own, not on an element styled `display: grid` or `flex`.
- Hide with `hidden`, not with opacity or off-screen positioning. `hidden` takes the panel out of the tab order and the accessibility tree; the other two leave focusable controls reachable but invisible.
- A changed `key` remounts a component just as conditional rendering does. Do not key a stateful panel on something that changes while the user is in it.
- If the state should reset on purpose (a new record is selected), reset it explicitly with a `key` on the record id. Do not rely on unmounting by accident.

## In a review

When a diff conditionally renders a component that owns form state or choices not yet applied, say what the user loses in concrete terms ("type a note, open Timeline, come back: the note is gone") and name one remedy from the table. If the spec or the description says the state persists, it is a bug and ranks with the bugs. If the spec is silent, ask, and still show the fix.
