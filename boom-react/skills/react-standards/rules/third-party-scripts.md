# Load third-party scripts after the page is usable

Analytics, tag managers, chat widgets, session replay, and A/B tools are not needed to render the page. Imported like ordinary modules, their SDKs join the main bundle and compete with the app's own code during hydration. Load them so the page becomes interactive first.

## Pick the loading method by what the vendor ships

| The vendor provides | Use |
|---|---|
| A component the vendor documents for Next.js that injects its own script after hydration (for example `@next/third-parties` for Google tags) | That component, as documented. Do not wrap it in anything. |
| A script URL or inline snippet | `next/script`. The default `afterInteractive` suits analytics; use `strategy="lazyOnload"` for anything not needed until the browser is idle, such as a chat widget. |
| Only an npm package: an SDK function, or a plain React component that bundles the SDK | A small Client Component that imports the SDK inside an effect, or loads the component with `dynamic()`, so it stays out of the main bundle. |

**Wrong**: both SDKs are imported at the top of a component rendered on every page.

```tsx
'use client'

import { initInsights } from '@acme/insights'
import { ChatWidget } from '@acme/chat'

export function Integrations({ userId }: { userId: string | null }) {
  useEffect(() => {
    initInsights({ userId })
  }, [userId])

  return <ChatWidget />
}
```

**Correct**: neither SDK is in the main bundle. The chat component's chunk is requested while the page hydrates; the insights SDK is requested after mount.

```tsx
'use client'

import dynamic from 'next/dynamic'

const ChatWidget = dynamic(() => import('@acme/chat').then((module) => module.ChatWidget), {
  ssr: false,
})

export function Integrations({ userId }: { userId: string | null }) {
  useEffect(() => {
    let cancelled = false
    import('@acme/insights')
      .then(({ initInsights }) => {
        if (!cancelled) initInsights({ userId })
      })
      .catch(() => {
        // A vendor SDK that fails to load must not break the page.
      })
    return () => {
      cancelled = true
    }
  }, [userId])

  return <ChatWidget />
}
```

`ssr: false` is valid here because this file is a Client Component. It is rejected in a Server Component, so the root layout renders `<Integrations />`; it does not call `dynamic()` itself. For an npm-only SDK this is enough: it is out of the main bundle. Do not add an idle-callback or timer helper to push it later; `lazyOnload` applies only when the vendor gives a script URL.

With a script URL instead of an SDK:

```tsx
import Script from 'next/script'

<Script src="https://widget.acme.example/loader.js" strategy="lazyOnload" />
```

## A loader that depends on an inline snippet

Many vendors ship two parts: an inline snippet that sets configuration on `window`, and a loader script that reads it. When you render these as plain `<script>` tags, do not put `async` on the loader. React 19 moves a `<script async src>` into `<head>` and leaves inline scripts where they were rendered, so the loader can run before its configuration exists.

```tsx
// Wrong: hoisted to <head>, may run before the inline snippet below it.
<script dangerouslySetInnerHTML={{ __html: `window.acmeSettings = { siteId: '${siteId}' }` }} />
<script async src="https://cdn.acme.example/loader.js" />

// Correct: defer keeps document order and does not block parsing.
<script dangerouslySetInnerHTML={{ __html: `window.acmeSettings = { siteId: '${siteId}' }` }} />
<script defer src="https://cdn.acme.example/loader.js" />
```

`async` is right for a script that depends on nothing and that nothing depends on. `defer` is right when order matters.

Render both tags in the document shell, not inside a `<Suspense>` boundary: React does not support `defer` on scripts in streamed content, and a deferred script runs only after the whole document has arrived. If the loader cannot wait that long, let the inline snippet create the loader's `<script>` element itself.

## Placement

- Put the integration in the layout for the routes that use it. A chat widget for the support section belongs in that section's layout, not the root layout.
- `strategy="beforeInteractive"` is only for scripts that must run before the app, such as a consent manager or bot detection. It must sit in the root layout. Never use it for analytics.

## Consent comes first

If the project gates tracking on consent, the consent state decides whether and when the script loads; this rule only decides how. Do not load a tracker earlier to capture more data, and do not add a consent mechanism the project does not have. If consent handling looks missing, say so.

## When not to defer

- The script must run before first paint to work at all (consent, anti-flicker for an experiment the page depends on). Follow the vendor's instructions.
- The vendor's Next.js component is already in use. It is fine as it is.

In a review, raise this when an SDK is imported statically into a component that renders on every page, and name the method from the table that fits. If the diff does not show which of these the vendor ships, say what you would check; do not assert that it joins the bundle.
