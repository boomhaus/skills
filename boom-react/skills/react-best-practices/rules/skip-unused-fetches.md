# Don't fetch what the branch won't use

A request should only pay for the data its code path reads. Two habits cause waste: awaiting something before a check that could have returned early, and fetching a value that only one branch needs on every call.

## Cheap checks first

Run synchronous checks on data you already hold before any async call that only matters if they pass.

```tsx
// Wrong: every render pays for the flag lookup, even for members who can never see the offer.
const enabled = await isEnabled('renewal-offer', member.id)
if (!enabled || !member.isActive || member.plan === 'trial') return null

// Correct: the lookup runs only for members who pass the local checks.
if (!member.isActive || member.plan === 'trial') return null
if (!(await isEnabled('renewal-offer', member.id))) return null
```

This applies after authentication. Do not move input validation ahead of the session check to save a lookup: it changes which status an unauthenticated caller receives (400 instead of 401).

## Make the fetch conditional

When only some paths need a value, fetch it only on those paths. If the condition is known before the first await, keep the fetch in the batch and make that member conditional, so the paths that need it lose nothing.

```ts
// Wrong: the sharing policy is loaded for internal links, which never read it.
const [document, policy] = await Promise.all([
  getDocument(input.documentId),
  getSharingPolicy(user.orgId),
])

// Correct: still one batch, but the policy is only requested when it will be read.
const isExternal = input.audience === 'external'
const [document, policy] = await Promise.all([
  getDocument(input.documentId),
  isExternal ? getSharingPolicy(user.orgId) : null,
])

if (!document) throw new NotFoundError('document')
if (isExternal && !policy?.allowExternalLinks) throw new ForbiddenError('external sharing is disabled')
```

## Defer or batch

- **The condition is known up front** (an argument, a field on data you already hold): use a conditional member of the batch, as above. Do not turn the batch into sequential awaits to skip one call.
- **The condition depends on a fetched result**: await that result, then fetch the second value only if needed. The sequential await is correct here; fetching both speculatively trades a certain cost for a possible saving.

## Authentication and existence checks stay first

Do not reorder a permission or existence check behind other work to save a round trip, and do not start loading caller-specific data before the caller is authenticated. A skipped fetch is a saving; a read that runs before authorisation is a risk, and it makes the unauthenticated path slower and able to fail with a server error.

## When the ticket asks for the fetch

If a spec lists a lookup as an unconditional step but only one branch reads the result, make it conditional and say so in the summary of the change. Do not silently follow the wasteful reading, and do not silently deviate.

Do this only when skipping the call changes nothing a caller can observe. If the spec attaches behaviour to the call itself, such as an error when a value is missing from its result, keep the call unconditional and say why.
