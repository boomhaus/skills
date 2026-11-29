# Render browser-only values without a mismatch or a jump

The server does not know what is in `localStorage`, the reader's time zone or locale, the viewport, or the system theme. Rendering such a value directly gives a hydration mismatch. The usual patches trade that for a different problem. Which fix is right depends on what the value changes.

## The value changes layout at first paint

A remembered sidebar width, a theme, a dismissed banner. Reading it in an effect, or through `useSyncExternalStore` with a server snapshot, removes the mismatch but still paints the server's guess first, so the page jumps.

Set it before the first paint with an inline script, and let CSS read the result.

```tsx
// app/layout.tsx (Server Component)
const restoreNavRail = `try{if(localStorage.getItem('nav-rail')==='collapsed')document.documentElement.dataset.navRail='collapsed'}catch(e){}`

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" suppressHydrationWarning>
      <body>
        <script dangerouslySetInnerHTML={{ __html: restoreNavRail }} />
        {children}
      </body>
    </html>
  )
}
```

```css
.rail { width: 240px; }
[data-nav-rail='collapsed'] .rail { width: 56px; }
```

- Put `suppressHydrationWarning` on the element the script changes. It covers that element's own attributes only, one level deep.
- Wrap storage access in `try`/`catch`; it throws when storage is blocked.
- The client component that toggles the value reads the same storage key through `useSyncExternalStore`, with the server's default as the server snapshot, so there is one source of truth. Its own markup (an `aria-expanded`, an icon) is wrong until hydration; the layout does not move because CSS already has the answer. If that markup matters before hydration, have the script set those attributes too and put `suppressHydrationWarning` on that element.
- With a Content Security Policy, the inline script needs a nonce or a hash. A static script can use a hash. In Next.js a nonce forces dynamic rendering, so on a static or revalidated page use a hash.
- The script runs when the document loads, not on client-side navigation. Keep it in the root layout. If the attribute belongs on an element in a nested layout, render the script as that element's first child and let the client store supply the value on client navigation.
- In development, Strict Mode's remount can reset attributes on `<html>` and `<body>` that are not in the JSX. If the attribute disappears in development only, re-apply it from the toggling component in a `useLayoutEffect`.

A cookie read on the server also works, but it makes the route dynamic. Do not suggest it for a statically generated or revalidated page.

## The value changes text only

A timestamp in the reader's time zone, a number in their locale, "3 minutes ago".

Do not silence this with `suppressHydrationWarning` alone. With the attribute, React 19 keeps the server's text: the reader sees the server's time zone and no warning. Without it, the mismatch is a hydration error and React re-renders that part of the page on the client.

If the text does not need the reader's zone (a business that works in one time zone), format it in a Server Component with an explicit `locale` and `timeZone`, print the zone, and stop there.

Otherwise, render a deterministic value on the server and swap to the local one after hydration.

```tsx
'use client'

const subscribe = () => () => {}

function useIsHydrated() {
  return useSyncExternalStore(subscribe, () => true, () => false)
}

export function LocalTime({ iso }: { iso: string }) {
  const isHydrated = useIsHydrated()

  return <time dateTime={iso}>{isHydrated ? formatInLocalZone(iso) : formatAsUtc(iso)}</time>
}
```

- The server fallback must come out identical in Node and in the browser. Build it from UTC parts by hand, or use a fixed format such as the ISO date. `Intl` output can differ between runtimes even with the same locale and zone.
- Keep the machine-readable value in `dateTime` so the content is correct before the swap.

## When neither applies

If the server can know the value (a cookie or header on a route that is already dynamic), render it on the server and skip all of this.

## In a review

Say what the reader sees: a jump on load, or the wrong time zone. Then name the fix for that case. An effect or `useSyncExternalStore` is not a fix for the layout case, and `suppressHydrationWarning` on its own is not a fix for the text case.
