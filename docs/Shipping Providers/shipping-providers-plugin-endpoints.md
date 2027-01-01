---
title: "Build the plugin endpoints"
excerpt: "Quote rates, save pickup points, book, track, and cancel shipments, and recover lost responses."
deprecated: false
hidden: false
metadata:
  robots: index
---

Scalev sends signed requests to the HTTPS origin in your manifest. [Verify each request](/docs/shipping-providers-sign-requests) and use its signed connection ID to select the account.

| Endpoint | Purpose |
| --- | --- |
| `POST /v1/quotes` | Return shipping rates for a route. |
| `PUT /v1/origins/{origin_id}` | Save or update a pickup point if you support `stored_origins`. |
| `POST /v1/shipments` | Book a pickup and issue a tracking number. |
| `GET /v1/shipments/{shipment_id}` | Report the current state and tracking history. |
| `POST /v1/shipments/{shipment_id}/cancel` | Cancel a booking or report that cancellation is pending. |
| `PUT /v1/shipments/{shipment_id}/close` | Stop monitoring a confirmed shipment and preserve its history. |
| `GET /v1/balance` | Return the merchant’s available balance if you support `balance`. |

## Conventions

- Money is whole rupiah, weight is grams, and times are RFC 3339 with an offset.
- `location_id` is the Indonesian government area code (Kemendagri) of a district, such as `32.73.01`, or of a village in it, such as `32.73.01.1001`. The first three parts always name the district.
- Scalev does not follow redirects and reads at most 1 MiB of a response.
- Return a JSON error with a reason the merchant can act on.

```json
{ "error": "Pickup address is outside coverage.", "error_code": "origin_unsupported" }
```

Do not put personal data or internal details in `error`.

## Quote rates

Return a rate for each requested service that covers the route.

```json
{
  "rates": [
    {
      "quote_id": "qt_42",
      "courier": "jne",
      "service": "REG",
      "currency": "IDR",
      "amount": 18000,
      "discounted_amount": 16000,
      "eta_days": { "min": 2, "max": 3 },
      "cod_supported": false,
      "expires_at": "2027-01-12T03:15:00Z"
    }
  ]
}
```

- A quote request has area codes, postal codes, and a weight. It never has a name, a street, or a phone number.
- Leave out a service you cannot deliver. An empty list means you do not cover the route. Do not return an error for it.
- Scalev drops a rate that is expired, not requested, or not a positive whole number. Your other rates stay.
- If you do not answer in time, the buyer sees the other providers' rates.

The buyer pays the rate they chose. If it expired before the booking, Scalev asks you for a new one. The buyer's price does not change, and the merchant sees the difference.

## Book a shipment

Every booking has an `Idempotency-Key` header. **Create at most one pickup for each key.** Save the key and a fingerprint of the body before you call the courier, and return the first result when the same request arrives again.

| Your answer | Meaning for Scalev |
| --- | --- |
| `201` with `state: "booked"` | The tracking number is final. `provider_shipment_id` and `tracking_number` are required. |
| `202` with `state: "booking_pending"` | You accepted it. Send `booking.confirmed` or `booking.failed` later. `operation_id` is required. |
| `400`, `401`, `403`, `404`, `422` | You will not make this booking. The merchant sees `error` and can book again. |
| `409` | The key or shipment was already used with other content. Scalev looks the shipment up. |
| `429` | Scalev waits for `Retry-After`, then checks the existing shipment. |
| `408`, `425`, `5xx`, a timeout, or an unreadable body | Unknown. Scalev looks the shipment up. |

Use a definitive rejection only when you know the courier did not create a pickup. Keep an accepted request pending while the outcome is uncertain.

If the courier gives you a sorting code, return it as `routing_code` with at most 50 characters. Scalev prints it on the label.

`attempt` rises with each booking of an order. It can start above 1 when the order had a booking before it reached your plugin, so do not use it to count your own bookings.

## Recover a lost response

A lost response can leave a valid pickup at the courier. Support `GET /v1/shipments/{shipment_id}` using Scalev’s ID even before a tracking number exists.

- If the courier accepted the booking, return the original booking, including its tracking number.
- If you accepted the request and still need to verify the outcome, return `200` with `booking_pending` and its operation ID. Keep that information across restarts.
- Use `404` with `error_code: "shipment_not_found"` only when you can prove your plugin never accepted the request. Scalev may then send the identical request with its original key. Enforce the same idempotency check.
- A timeout, failed lookup or generic `404` leaves the outcome unknown. For `429`, respect `Retry-After` and retry only the same GET, including any cursor. Never restart the pickup workflow because a read failed.

## Track a shipment

Return the booking state with the same tracking fields as a `tracking.updated` event.

```json
{
  "shipment_id": "0199f0c2-7a10-7b52-9c33-1d2e3f405162",
  "state": "booked",
  "provider_shipment_id": "ps_90211",
  "provider_order_ref": "ORDER-90211",
  "tracking_number": "0012345678",
  "sequence": 2,
  "occurred_at": "2027-01-13T02:00:00Z",
  "outcome": "in_transit",
  "provider_status": "DEPARTED",
  "scans": [
    {
      "scan_id": "scan-2",
      "occurred_at": "2027-01-13T02:00:00Z",
      "code": "DEP",
      "description": "Departed Jakarta"
    }
  ],
  "next_cursor": null
}
```

- Leave out `outcome` until something happens to the parcel. Return `scans` as an empty list.
- Return at most 100 scans. Send a new `next_cursor` when there are more and accept it back as `cursor`. Keep retrying a failed page at the same cursor.
- Track supports explicit lookups and helps recover uncertain bookings and cancellations.
  Order pages use stored updates. Scalev does not poll confirmed shipments or call Track for gaps.
  Deliver each new status and scan through [shipment events](/docs/shipping-providers-events).

## Close a shipment

Every provider that books shipments must implement `PUT /v1/shipments/{shipment_id}/close` on its own service origin. Scalev sends this [signed request](/docs/shipping-providers-sign-requests) when an order is completed, closed or confirmed returned. Keep tracking a return while it is on its way back.

```http
PUT /v1/shipments/0199f0c2-7a10-7b52-9c33-1d2e3f405162/close
Host: shipping.example
Content-Type: application/json
Scalev-Connection-Id: 0199f0c2-7a10-7b52-9c33-1d2e3f405166
Idempotency-Key: close_0199f0c2-7a10-7b52-9c33-1d2e3f405162
```

The example omits the signature headers. Verify the signature, then match the connection, shipment ID, provider reference and tracking number to the same confirmed booking.

```json
{
  "connection_id": "0199f0c2-7a10-7b52-9c33-1d2e3f405166",
  "shipment_id": "0199f0c2-7a10-7b52-9c33-1d2e3f405162",
  "provider_shipment_id": "shipment_712",
  "tracking_number": "0012345678"
}
```

Stop monitoring the shipment and generating new tracking events. Keep the original tracking number, carrier outcome and scan history available through the shipment lookup. Never cancel the carrier booking, request another pickup or charge the merchant for closure.

Return `200` with the same references and `state` set to `closed`. A repeated request with the same key and content must produce the same result, including after a restart.

```json
{
  "shipment_id": "0199f0c2-7a10-7b52-9c33-1d2e3f405162",
  "state": "closed",
  "provider_shipment_id": "shipment_712",
  "tracking_number": "0012345678"
}
```

Return `404 shipment_not_found` for an unknown shipment on this connection, or `409 reference_mismatch` if the references disagree. Leave pending bookings and cancellations unchanged and return `409`. Scalev retries an unconfirmed closure with the same key and a fresh signature. For `429`, include `Retry-After`.

## Cancel a shipment

| Your answer | Meaning for Scalev |
| --- | --- |
| `200` with `state: "canceled"` | Scalev clears the tracking number and the merchant can book again. |
| `200` with `state: "cancel_pending"` | The courier has to confirm. Send `cancellation.confirmed` or `cancellation.rejected` later. |
| `409` with `not_cancelable` | The booking stays in place. Give the merchant a reason in `error`. |
| A timeout, `429` or `5xx` | Keep the cancellation pending. Scalev checks the same shipment. |

Canceling a shipment that is already canceled succeeds again.

## Save a pickup point

With `stored_origins`, Scalev sends a pickup point when the merchant sets it up or changes the address or contact. Return the `revision` you now use as `applied_revision`. A booking then names only `origin_id` and `revision`.

- `name` is the merchant's name for the warehouse. Show it when your own account lists pickup points.
- `contact` is the contact of the warehouse. When the merchant left it empty, it is an admin of the warehouse or the owner of the business.
- `origin_ref` is the reference you returned for this pickup point, sent back to you. Update that pickup point instead of creating another one. Leave it out of your answer to keep it.

Without the capability, each booking carries the full contact and address.
