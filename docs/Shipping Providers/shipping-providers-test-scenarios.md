---
title: "Test your plugin"
excerpt: "Run the sandbox test, and rehearse lost responses, delayed tracking numbers, repeated events, cancellations, and returns."
deprecated: false
hidden: false
metadata:
  robots: index
---

Use an isolated sandbox and simulated carrier responses. Confirm the sandbox cannot send a pickup or charge a real account before you run a test.

## The sandbox test

Choose **Run test** on your app’s **Shipping plugin** page. Review each result in the report.

| Check | Passes when |
| --- | --- |
| `rejects_bad_signature` | You answer `401` to a request signed with the wrong key. |
| `unknown_shipment` | You answer `404` with `shipment_not_found` for a shipment you never received. |
| `quotes` | You return a usable rate within 4 seconds for 1,300 g from `31.71.01` to `32.73.01`. |
| `stored_origins` | You accept the same pickup point twice. Skipped without the capability. |
| `booking` | You return a booking with a tracking number, or a pending operation. |
| `booking_replay` | Repeating the request returns the original booking. |
| `booking_conflict` | Other content under a used key gets `409`. |
| `track` | You return the booked shipment with the same references. |
| `cancellation` | You cancel a second shipment, and accept the cancellation twice. |
| `closure` | You close a third confirmed shipment twice, then return `closed` and the original references on lookup. |
| `balance` | You return a balance. Skipped without the capability. |
| `webhook` | Scalev applied your signed `tracking.updated` event for the shipment in the report. |

`webhook` shows **waiting** until your event arrives. The report has the connection ID and shipment ID to send it for.

Pass the [shipment closure](/docs/shipping-providers-plugin-endpoints#close-a-shipment) check before production approval. Test with a booking that confirms immediately. Simulate losing the first response. Verify that closing the shipment leaves its carrier booking intact and that a later carrier notification cannot restart tracking.

Check the sandbox address and public keys in the manifest before you submit it for review.

## Scenarios to rehearse

Use current timestamps in your tests. Check both regular and COD services with complete origin and destination information, including village and postal codes. Repeat with an unavailable service and a missing price. Never substitute a zero price.

### A service that does not cover the route

When Scalev asks for `REG` and `YES` but only `REG` covers the route, return `200` with one rate.

```json
{
  "rates": [
    {
      "quote_id": "qt_43",
      "courier": "jne",
      "service": "REG",
      "currency": "IDR",
      "amount": 18000,
      "eta_days": { "min": 2, "max": 3 },
      "cod_supported": false,
      "expires_at": "2027-01-12T03:15:00Z"
    }
  ]
}
```

If neither covers it, return `{ "rates": [] }`.

### Too many requests

```http
HTTP/1.1 429 Too Many Requests
Retry-After: 30
Content-Type: application/json

{ "error": "Too many requests.", "error_code": "rate_limited" }
```

For a booking, Scalev waits 30 seconds and then looks the shipment up. For a quote, the buyer sees the other providers' rates.

### A lost booking response

1. Scalev sends a booking. You create the pickup, but the connection drops before your answer arrives.
2. The order shows that it is waiting for you. No second pickup is possible.
3. Scalev calls `GET /v1/shipments/{shipment_id}`.
4. You return `200` with `state: "booked"` and the tracking number. The order is booked.

Interrupt recovery, restart the plugin and repeat the lookup. Verify one pickup, at most one charge and the original tracking number. Return `429` with `Retry-After`, then a timeout, then the original booking. Verify each retry uses the same GET and cursor. A generic `404` and a failed GET must both leave the booking unresolved.

### Balance, credentials and partial batches

Test a declined booking with an empty balance and verify the merchant sees how to recover. Simulate a top-up and verify the next eligible request uses the updated balance. Test expired credentials separately. Reconnect only to the same account.

Submit a batch with a success, a definite rejection and a pending booking. Restart the plugin. Confirm each item retains its own outcome. Resolve the pending booking through a lookup without repeating the successful item.

### A lost booking request

Simulate a request that never reached your plugin. Only after verifying that the shipment was never accepted, answer the lookup with `404` and this body.

```json
{ "error": "Unknown shipment.", "error_code": "shipment_not_found" }
```

If Scalev sends the booking again, verify that the `Idempotency-Key` and body match and that a repeated delivery cannot create a second pickup.

### A tracking number that comes later

Return `202` with an operation ID while the courier prepares the tracking number.

```json
{
  "shipment_id": "0199f0c2-7a10-7b52-9c33-1d2e3f405162",
  "state": "booking_pending",
  "operation_id": "op_41"
}
```

When the courier issues the tracking number, send `booking.confirmed` with `provider_shipment_id` and `tracking_number`. Until then, answer lookups with the same `booking_pending` body.

### Updates without a request

Send three events for one shipment, with `sequence` 1 to 3 and the outcomes `picked_up`, `in_transit`, and `delivered`. Check that the order updates from the signed events alone, without a shipment lookup.

### A repeated event

Send the same event twice with two different signatures. Both get `204`. The merchant sees one scan and one status change.

Then change the `outcome` and send it under the same `event_id`. Scalev answers `409` with `event_id_reused`.

### A missed event

Send `sequence` 1, then `sequence` 3. Verify that Scalev applies the third event without
requesting Track. Deliver event 2 late. Its missing scans should appear once while the shipment
keeps the status from event 3.

Test an explicit Track lookup separately. Return the current status and history in the following format.

```json
{
  "shipment_id": "0199f0c2-7a10-7b52-9c33-1d2e3f405162",
  "state": "booked",
  "provider_shipment_id": "ps_90211",
  "tracking_number": "0012345678",
  "sequence": 3,
  "occurred_at": "2027-01-13T09:00:00Z",
  "outcome": "out_for_delivery",
  "provider_status": "OUT_FOR_DELIVERY",
  "scans": [
    { "scan_id": "scan-2", "occurred_at": "2027-01-13T02:00:00Z", "code": "DEP", "description": "Departed Jakarta" },
    { "scan_id": "scan-3", "occurred_at": "2027-01-13T09:00:00Z", "code": "OFD", "description": "Out for delivery" }
  ],
  "next_cursor": null
}
```

### A cancellation

Return `200` and `canceled` for a confirmed cancellation. If the courier refuses the cancellation, return `409` with a reason.

```json
{ "error": "The parcel was already picked up.", "error_code": "not_cancelable" }
```

Also rehearse `cancel_pending`, followed by `cancellation.confirmed` in one run and `cancellation.rejected` in another. A new booking after a cancellation has a new shipment ID and a higher `attempt`.

### A return

Send `outcome: "returning"` when the parcel turns around and `outcome: "returned"` when the sender has it. The merchant then confirms the return in Scalev, so do not send a cancellation.
