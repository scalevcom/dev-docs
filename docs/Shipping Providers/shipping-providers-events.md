---
title: "Send shipment events"
excerpt: "Report bookings, cancellations, and every tracking update to Scalev as they happen."
deprecated: false
hidden: false
metadata:
  robots: index
---

Your plugin is responsible for tracking each shipment. Subscribe to your carrier’s notifications
or poll its tracking API. As soon as you detect a change, queue a signed event for Scalev.
Scalev automatically updates the order and its history, including final delivery, even when
nobody opens the order. Keep the event until Scalev acknowledges it or returns a permanent
error. Retry transient failures with the same body and event ID and a fresh signature.

```http
POST /v3/shipping-providers/connections/{connection_id}/shipments/{shipment_id}/events
Host: api.scalev.com
Content-Type: application/json
```

Sign every event. See [Sign requests](/docs/shipping-providers-sign-requests). The [API reference](/reference/createshippingprovidershipmentevent) lists every field.

When Scalev [closes a shipment](/docs/shipping-providers-plugin-endpoints#close-a-shipment), stop monitoring it and sending new tracking updates. Keep previous scans available. You can use carrier notifications, polling or both while the shipment is open.

## Tracking updates

```json
{
  "event_id": "evt_96",
  "type": "tracking.updated",
  "provider_shipment_id": "ps_90211",
  "tracking_number": "0012345678",
  "sequence": 5,
  "occurred_at": "2027-01-14T09:20:00+07:00",
  "outcome": "delivered",
  "provider_status": "DELIVERED",
  "scans": [
    {
      "scan_id": "scan_17",
      "occurred_at": "2027-01-14T09:18:00+07:00",
      "code": "POD",
      "description": "Received at destination"
    }
  ]
}
```

- `event_id` identifies the event. Keep it when you repeat the event.
- `sequence` starts at 1 and rises by one with each tracking update of the shipment.
- `outcome` is the state of the whole parcel. `provider_status` is your own text, which the merchant sees.
- `scans` holds up to 100 new scans. A stable `scan_id` keeps each scan once.
- `occurred_at` is when it happened, at most 10 minutes ahead of the current time.

| `outcome` | Use it when | What happens to the order |
| --- | --- | --- |
| `awaiting_pickup` | The courier has not taken the parcel. | Nothing. |
| `picked_up`, `in_transit`, `out_for_delivery` | The parcel is on its way. | The merchant sees the new status. |
| `delivered` | The recipient has the parcel. | Scalev completes the order by the merchant's usual rules. |
| `returning` | The parcel is on its way back. | The order is marked as returning. |
| `returned` | The parcel is back at the sender. | The merchant confirms the return. |
| `exception` | Something is wrong, such as a damaged parcel or a failed attempt. | The merchant sees it. The order does not change. |

Send only the shipment details. A tracking event cannot change a price or mark a payment or COD remittance as paid.

## Booking and cancellation results

After `booking_pending`, send `booking.confirmed` or `booking.failed` when you learn the result.

```json
{
  "event_id": "evt_booking_41",
  "type": "booking.confirmed",
  "occurred_at": "2027-01-12T03:20:00Z",
  "provider_shipment_id": "ps_90211",
  "provider_order_ref": "ORDER-90211",
  "tracking_number": "0012345678",
  "routing_code": "BDO-21"
}
```

```json
{
  "event_id": "evt_booking_42",
  "type": "booking.failed",
  "occurred_at": "2027-01-12T03:20:00Z",
  "error_code": "origin_unsupported",
  "error": "Pickup address is outside coverage."
}
```

`cancellation.confirmed` and `cancellation.rejected` have the same shape. `cancellation.rejected` also carries `error_code` and `error`. These four types do not need a `sequence`. Only `booking.failed` can leave out `provider_shipment_id`, because a booking can fail before you have an ID for it.

## Deliver reliably

Save the event on your side first, then send it until Scalev accepts it.

| Answer | What to do |
| --- | --- |
| `204` | Scalev stored the event. You are done. Sending it again is harmless. |
| A timeout, `429`, or `5xx` | Repeat it with the same `event_id` and body and a new signature. Wait longer each time, and respect `Retry-After`. |
| `401` | Fix your signature or key. See [signature checks](/docs/shipping-providers-sign-requests). |
| `403` | The merchant disconnected, or Scalev restricted your plugin. Stop. |
| `404` | The shipment is not on this connection. Check both IDs. |
| `409` | You used this `event_id` for other content. Give each event its own ID. |
| `413`, `422` | The event is too large or does not match the contract. Fix it before you send it again. |

## Order and gaps

Use the sequence number to handle out-of-order updates.

- A higher `sequence` updates the shipment.
- A lower one adds the scans that were missing and changes nothing else. A parcel never goes from delivered back to in transit.
- Scalev applies newer events even when a number is missing. Retry the missing event yourself.
  Its scans can still be added after later events arrive.
- If you retry a sequence, keep the outcome and carrier status identical. Use a higher sequence for a change.

An event can arrive before your booking response does. Include the tracking number and provider shipment ID so Scalev can confirm the booking.
