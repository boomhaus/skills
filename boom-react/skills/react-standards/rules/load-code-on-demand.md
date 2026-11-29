# Load client code when it is needed, not with the page

Everything a Client Component imports at the top of the file ships with the page that renders it, whether or not the user ever sees it. A charting library behind a second tab, an editor inside a modal, or a data table behind a checkbox is downloaded and parsed by every visitor. Split it out so it loads when the user gets there.

## What to split

Split when both are true:

- the code is not visible on first render: a non-default tab, a modal or drawer, a section behind a toggle, a step later in a flow
- it pulls in something substantial: charts, rich-text or code editors, maps, PDF or spreadsheet handling, syntax highlighting, a large static data module

Do not split content that is on screen when the page loads. That adds a round trip and a layout jump for no saving.

## A component: `next/dynamic` inside a Client Component

**Wrong**: the chart library loads for everyone, although the Overview tab is the default.

```tsx
'use client'

import { ActivityChart } from './ActivityChart' // imports recharts

export function ProgressTabs({ summary, activity }: ProgressTabsProps) {
  const [tab, setTab] = useState<'overview' | 'activity'>('overview')

  return (
    <>
      <TabList value={tab} onChange={setTab} />
      {tab === 'overview' ? <Overview summary={summary} /> : <ActivityChart data={activity} />}
    </>
  )
}
```

**Correct**: the chart is its own chunk, requested when the tab is first opened.

```tsx
'use client'

import dynamic from 'next/dynamic'

const ActivityChart = dynamic(
  () => import('./ActivityChart').then((module) => module.ActivityChart),
  { loading: () => <ChartPlaceholder /> },
)
```

- Call `dynamic()` at module scope in a **Client Component**. Next.js does not split a Client Component that a Server Component imports dynamically, and `ssr: false` is rejected in a Server Component.
- Use `ssr: false` only when the component cannot render on the server (it touches `window` at import). Otherwise leave server rendering on.
- Give `loading` a placeholder with the dimensions of the real content. Use the project's existing skeleton if there is one.
- Outside Next.js, `React.lazy` with a `<Suspense>` boundary does the same job.

## A module or data file: `import()` at the point of use

When the thing to defer is not a component (a country list, a parser, an export library), import it where the interaction happens and keep only the type at the top.

```tsx
import type { Region } from '@/data/regions'

function loadRegions() {
  return import('@/data/regions').then((module) => module.REGIONS)
}
```

Call `loadRegions()` from the event handler or an effect and hold the result in state. While it loads, disable the control that needs it and show the project's existing loading indicator; if it fails, let the user retry. If the project has no copy for either state, add the minimum and list it in your notes. After a successful load the bundler returns the same module, so a second call costs nothing.

## Start loading on intent

When a control's only job is to open the deferred code, start the import as soon as the user shows intent, so it is usually ready by the click. Keep the `import()` inside `dynamic()` and add a separate preload function for the same path:

```tsx
const PdfAnnotator = dynamic(() => import('./PdfAnnotator').then((module) => module.PdfAnnotator))

function preloadAnnotator() {
  // A failed preload is not an error; the click will try again.
  import('./PdfAnnotator').catch(() => {})
}

<button onPointerEnter={preloadAnnotator} onFocus={preloadAnnotator} onClick={open}>
  Annotate
</button>
```

- Do not preload from a control every user passes on the way to something else, such as a checkbox or field in a form's tab order: focus there is not intent, and the saving is lost.
- Do not wrap a control in an extra element to catch the events. If the component takes no event props, skip the preload and say so.
- No `typeof window` guard is needed: event handlers and effects only run in the browser.

## When not to split

- The component is small or uses only what the page already loads. A chunk has overhead; a twenty-line component does not earn one.
- The content is on the first view, or most users open it immediately.
- The library is already used elsewhere on the same page, so it ships anyway.

In a review, raise a missing split only when you can name the library and say why most visitors never reach it.
