# Start each call as soon as its inputs exist

Batching independent calls with `Promise.all` is the baseline. The waste that survives is a call placed after a batch although it needed only one member of that batch: it waits for the slowest member for no reason.

**Authentication and existence checks stay first.** This rule applies only to calls made after the caller is authenticated and the resource is confirmed to exist and to belong to them. Never start a caller-specific read ahead of those checks to save a round trip, and never fold such a check into the batch you are flattening. The examples below start from the point where those checks have passed; the section on this further down shows the full shape.

Reviewer's question for every await that follows a batch: **does this call need every member of the batch, or just one?**

## Wrong

The carrier lookup needs only the shipment, but it cannot start until the exchange rates have also arrived.

```ts
const [shipment, rates] = await Promise.all([getShipment(shipmentId), getExchangeRates()])
const carrier = await getCarrier(shipment.carrierId)
```

## Correct

Chain the dependent call off the one result it needs, then await everything together.

```ts
const shipmentPromise = getShipment(shipmentId)
const carrierPromise = shipmentPromise.then((shipment) => getCarrier(shipment.carrierId))

const [shipment, rates, carrier] = await Promise.all([
  shipmentPromise,
  getExchangeRates(),
  carrierPromise,
])
```

No library is needed for this. If the graph has more than two levels, name each promise after what it resolves to and keep one `Promise.all` at the end.

## Lists: chain per item

The same waste appears when two `Promise.all` calls run back to back over one list and the second only needs each item's own result from the first.

**Wrong**: no ticket lookup can start until the slowest attendee has loaded.

```ts
const attendees = await Promise.all(attendeeIds.map((id) => getAttendee(id)))
const tickets = await Promise.all(attendees.map((attendee) => getTicket(attendee.ticketId)))
```

**Correct**: each item's second call starts as soon as its own first call returns.

```ts
const rows = await Promise.all(
  attendeeIds.map(async (id) => {
    const attendee = await getAttendee(id)
    const ticket = await getTicket(attendee.ticketId)
    return { attendee, ticket }
  }),
)
```

Keep two phases when the second phase gains from seeing the whole first phase: many items share the same id and you deduplicate before fetching, or the data layer offers one batched call (`getTickets(ticketIds)`). One batched query beats many chained ones. In a review, name the wait ("ticket lookups cannot start until every attendee has loaded") and say which of these applies. If the code does not show whether ids repeat or whether a batched call exists, ask the author; do not assert it.

Chaining changes when calls start, not how many there are. If the project already has a concurrency limiter, keep using it inside the per-item function.

## Authentication and existence checks stay first

A check that decides whether the request may proceed is not part of the graph to flatten. Await it, return early if it fails, then fan out.

```ts
const session = await getSession()
if (!session) return unauthorized()

const shipment = await getShipment(shipmentId)
if (!shipment || shipment.orgId !== session.orgId) return notFound()

const [carrier, events, rates] = await Promise.all([
  getCarrier(shipment.carrierId),
  getTrackingEvents(shipment.id),
  getExchangeRates(),
])
```

This costs a round trip compared with starting everything at once, and that is the accepted price:

- nothing caller-specific is read before the caller is authenticated and authorised
- a missing or foreign resource does not trigger the other calls
- the 401 and 404 paths do not wait on, or fail because of, unrelated lookups

Only work that is the same for every caller and has no side effects, such as a public catalogue, may start before the checks. Do it when the saving is real, not by default.

## Promises you start and may not await

Starting a promise early and then returning before it is awaited leaves its rejection unhandled, which can crash the process or flood the logs. Prefer the gated shape above; if an early start is deliberate, attach `.catch(() => {})` to the promise where it is created (a later `await` of it still rejects).

## When not to restructure

- The dependent call needs the whole batch. Then the sequence is already right.
- The calls must run in order because of side effects (charge, then mark as paid).
- The batch members are all fast and the restructured code is noticeably harder to read. Leave it, and do not raise it in review.
