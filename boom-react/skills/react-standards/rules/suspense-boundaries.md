# Put data-dependent sections behind their own Suspense boundary

A server component that awaits data at the top blocks everything it returns. If the page awaits, the user sees nothing — no header, no navigation, no layout — until the slowest query finishes. Move each await into the section that needs it and wrap that section in `<Suspense>`, so the shell renders at once and each section streams in when its data is ready.

## Wrong

The whole page waits for both queries, although the header and layout need neither.

```tsx
export default async function DashboardPage() {
  const [usage, invoices] = await Promise.all([fetchUsage(), fetchInvoices()])

  return (
    <DashboardShell>
      <DashboardHeader />
      <UsageChart data={usage} />
      <InvoiceList invoices={invoices} />
    </DashboardShell>
  )
}
```

## Correct

The page is synchronous. Each section owns its await and its boundary.

```tsx
export default function DashboardPage() {
  return (
    <DashboardShell>
      <DashboardHeader />
      <Suspense fallback={<UsageChartSkeleton />}>
        <UsageSection />
      </Suspense>
      <Suspense fallback={<InvoiceListSkeleton />}>
        <InvoiceSection />
      </Suspense>
    </DashboardShell>
  )
}

async function UsageSection() {
  const usage = await fetchUsage()
  return <UsageChart data={usage} />
}

async function InvoiceSection() {
  const invoices = await fetchInvoices()
  return <InvoiceList invoices={invoices} />
}
```

Sibling boundaries fetch in parallel, because each section starts rendering without waiting for the other.

## Placing the boundaries

- One boundary per section that can appear on its own. Two sections that only make sense together share one boundary.
- When two sections need the same data, start the promise once in the parent without awaiting it, pass the promise down, and await it in each section.
- Use the fallback the project already has for that section. If there is none, a skeleton with the section's dimensions is enough; do not invent loading copy.

## Awaits that stay above the first boundary

Anything that decides what the response is must resolve before streaming starts, so it stays in the page body:

- the session or permission check
- data that leads to `redirect()` or `notFound()`
- data used by `generateMetadata`

Once the first boundary has streamed, the status code and headers are already sent.

## When not to add a boundary

- The data decides the layout of everything around it, so a fallback would cause a visible jump.
- The page has nothing else to show early: no header, navigation, or other section that could render first.
- The content is a single line inside the header or another block that is already rendering. Keep its fetch above the boundary.
- The query is fast enough that the fallback would only flash.
- The content has to be in the initial HTML for a consumer that does not wait for the stream.

In those cases awaiting in the page is the right choice. In a review, raise a missing boundary only when static shell content is visibly held back by data it does not use, and suggest the smallest change that fixes it. Do not redesign the page's data helpers to add more boundaries.
