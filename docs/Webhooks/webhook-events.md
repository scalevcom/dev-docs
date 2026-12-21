---
title: "Webhook Events"
excerpt: "Review the webhook event types currently sent by Scalev."
deprecated: false
hidden: false
metadata:
  robots: index
---
When you save an active endpoint, Scalev sends a [signed test event](/docs/enabling-webhooks#handle-the-test-event) with empty `data`. For regular deliveries, select the events your integration needs.

* `email.sent`, `email.delivered`, `email.delivery_delayed`, `email.bounced`, `email.complained`, `email.opened`, `email.failed` and `email.suppressed` report [transactional email delivery](/docs/send-transactional-email#delivery-events) to business endpoints.
* `shipment.status.updated` reports a shipment status change.
* `whatsapp.message.received` reports an incoming WhatsApp message.
* `whatsapp.message.status.updated` reports a WhatsApp message status change.
* `order.created`: Triggered when a new order is created.
* `order.epayment_created`: Triggered when the payment of an order using e-payment is successfully created. When this event occurs, customers can actually pay with the various methods provided by the e-payment provider in your account.
* `order.updated`: Triggered when an existing order is updated.
* `order.deleted`: Triggered when an order is deleted.
* `order.status_changed`: Triggered when the status of an order changes.
* `order.payment_status_changed`: Triggered when the payment status of an order changes.
* `order.spam_created`: Triggered when a spam order is created.
* `payment.received`: Triggered when an order's payment status becomes `paid` or `settled`. Use this stable event for payment-driven fulfillment.
* `payment.failed`: Triggered when an order's payment status becomes `conflict`.
* `subscription.created`: Triggered when an order with a recurring variant creates a subscription.
* `subscription.activated`: Triggered when the first order of a subscription is paid and its first period starts.
* `subscription.renewed`: Triggered when a paid renewal starts the next period of a subscription.
* `subscription.canceled`: Triggered when a requested cancellation takes effect at the end of the paid period.
* `subscription.expired`: Triggered when a period ends without a paid renewal.
* `subscription.activation_failed`: Triggered when the first order of a subscription is canceled before it is paid.
* `subscription.item_upgraded`: Triggered when the buyer pays for an immediate upgrade of one subscription item.
* `subscription.item_revoked`: Triggered when you withdraw access to one subscription item.
* `subscription.item_reactivated`: Triggered when you restore access to one subscription item.
* `checkout_intent.abandoned`: An unfinished contactable checkout intent has been idle for at least 15 minutes.
* `checkout_intent.completed`: A contactable checkout intent is linked to a successfully created order.

`payment.received` and `payment.failed` use the same `data` shape as
`order.payment_status_changed`. The payment payload identifies the order and
customer but does not include `orderlines`. Subscribe to `order.created` as well
when fulfillment depends on purchased variants.

Webhook delivery is at least once. Store `unique_id` with a unique constraint and
make event processing idempotent. A payment can produce separate
`payment.received` events at `paid` and `settled`; use your fulfillment key to
prevent duplicate delivery.

Order webhook payloads use one canonical `payment_method`; virtual accounts use
flat values such as `va_bca`. `payment_link_id` and `is_from_payment_link`
preserve PayLink origin after a paid order reports the concrete method
that the buyer used.

## Subscription events

Subscription events describe the recurring products you sell to your own customers. See [How subscriptions work](/docs/subscriptions-overview) for the lifecycle and [Sell software by subscription](/docs/sell-subscription-software-with-scalev) for a complete integration.

In every subscription event, `data.id` is the subscription ID, the same value you pass to `GET /v3/subscriptions/{id}`. `data.customer` identifies the buyer and `data.status` is the subscription status at the time of the event.

| Event | `data` contains |
| --- | --- |
| `subscription.created`, `subscription.activated`, `subscription.renewed` | The subscription with its period, `store`, and `subscription_items`. Each item carries its `status`, its `entitlement_status`, and its `variant`, including `variant.unique_id`. The list includes items that have stopped. |
| `subscription.canceled` | Status fields and `canceled_items`, the items that stopped. `status` is `canceled` when the whole subscription ended. `canceled_items` is empty when a plan change moved the last item to a new subscription. |
| `subscription.expired`, `subscription.activation_failed` | Status fields only. No items. |
| `subscription.item_upgraded` | `status`, the changed `subscription_item`, and `previous_variant`. |
| `subscription.item_revoked`, `subscription.item_reactivated` | `status` and the changed `subscription_item`. |

Use subscription events, not order or payment events, to grant and remove subscription access. A renewal order produces `order.created` and `payment.received` like any other order, but those payloads do not name the subscription.

Keep these timing rules in mind:

- `subscription.created` is sent before payment, with `status` set to `unactivated`. When the order is already paid at creation, `status` is `active` and no separate `subscription.activated` follows. For an order flagged as probable spam, the event waits until you mark the order as not spam.
- A change to a plan with a different billing period creates a new subscription at renewal. That subscription produces `subscription.created` and then `subscription.activated`, both with `status` set to `active`.
- `subscription.renewed` is sent when the new period starts, not when the buyer pays the renewal order. Its `current_period_start` and `current_period_end` describe the new period.
- `subscription.canceled` is sent when the subscription stops, not when the cancellation is requested. No event is sent for a cancel or resume request, for the creation of a renewal order, or for a scheduled downgrade.
- `subscription.renewed`, `subscription.expired`, and `subscription.canceled` are sent within several minutes of the end of the period, not at the exact second.

For example, the first payment of a monthly plan produces this event:

```json
{
  "event": "subscription.activated",
  "unique_id": "event_EXAMPLE_UNIQUE_ID",
  "timestamp": "2026-12-09T03:00:02.418930Z",
  "data": {
    "id": "0199b2f4-6c1e-7a52-9d3b-5e8f1c2a7b40",
    "subscription_id": "SUB-261209KQZRTWA",
    "interval": "month",
    "interval_count": 1,
    "current_period_start": "2026-12-09T03:00:02.000000Z",
    "current_period_end": "2027-01-09T03:00:02.000000Z",
    "status": "active",
    "activated_at": "2026-12-09T03:00:02.000000Z",
    "canceled_at": null,
    "expired_at": null,
    "is_cancel_at_period_end": false,
    "business": {
      "username": "username",
      "unique_id": "K3M8Q2ZT7XW4N9PA",
      "client_id": "41750fd8-e7e2-4887-b348-04c01a547ae0"
    },
    "customer": {
      "id": 4821,
      "email": "budi@example.com",
      "phone": "+6281234567890",
      "name": "Budi Santoso",
      "confirmed_at": null,
      "created_at": "2026-12-09T02:55:10Z",
      "last_updated_at": "2026-12-09T02:55:10Z",
      "status": "active"
    },
    "store": { "name": "Example Store" },
    "subscription_items": [
      {
        "id": "0199b2f4-6c40-7e11-b2a3-9c8d7e6f5a41",
        "quantity": 1,
        "unit_price": "99000.00",
        "currency": "IDR",
        "status": "active",
        "variant_id": 456,
        "product_id": 731,
        "orderline_id": "0199b2f4-5d02-7b8a-9c1d-2e3f4a5b6c7d",
        "license_id": null,
        "entitlement_id": "0199b2f4-6c55-7f20-8a9b-0c1d2e3f4a5b",
        "entitlement_status": "active",
        "variant": {
          "id": 456,
          "unique_id": "variant_Qm3xT7pLk2ZsW9aBcD4eFgHj",
          "name": "Pro Monthly",
          "sku": null,
          "product_name": "Example App",
          "price": "99000.00",
          "currency": "IDR",
          "images": [],
          "item_type": "digital",
          "is_file_enabled": false,
          "is_lms_enabled": false,
          "is_license_enabled": false,
          "pricing_type": "recurring",
          "interval": "month",
          "interval_count": 1,
          "validity_period_unit": null,
          "validity_period": null
        }
      }
    ],
    "inserted_at": "2026-12-09T02:55:10.214000Z",
    "updated_at": "2026-12-09T03:00:02.000000Z"
  }
}
```

`data` is the subscription as it was when the event occurred. Delivery is at least once and order is not guaranteed, so deduplicate by `unique_id` and read `GET /v3/subscriptions/{id}` when an event arrives older than one you already applied. See [Payload example](/docs/payload-example) for the other subscription payloads.

## Checkout intent events

Checkout capture requires an eligible active business subscription. Events are emitted only for intents with a valid normalized email or phone. See [checkout intents](/docs/checkout-intents) for browser capture, merchant reads, and recovery links.

`checkout_intent.abandoned` is emitted at most once per intent when it first qualifies for abandonment. Delivery may occur after the 15-minute threshold. Resuming makes the current intent active again; another idle period does not emit a second abandoned event. An intent completed before abandonment is processed does not emit an abandoned event.

`checkout_intent.completed` is emitted when successful order creation completes the intent, including contact details captured from that order. It does not indicate successful payment. An intent can complete without a prior abandoned event.

Both events use the merchant checkout-intent detail data shape plus `last_sequence` and `occurred_at`. These fields identify the captured snapshot version and event occurrence time. Contact fields are under `customer`; safe form fields, item snapshots, and campaign attribution are included. Storefront intents have `page: null`. The completed event has the linked `order`. The abandoned event can include `recovery_url` and `recovery_url_expires_at`; both are null for completed intents or a missing or untrusted source URL. A recovery URL contains a private `cip_` prefill capability valid for 30 days from issuance. The `cit_` write capability is never included.

For example, an abandoned intent can have this payload:

```json
{
  "event": "checkout_intent.abandoned",
  "unique_id": "event_EXAMPLE_UNIQUE_ID",
  "timestamp": "2026-09-16T01:15:00Z",
  "data": {
    "id": "019c9db5-0fcb-7df3-8c6b-1827b568a61c",
    "form_widget_id": "storefront-checkout",
    "status": "abandoned",
    "last_sequence": 1,
    "occurred_at": "2026-09-16T01:15:00Z",
    "contactable": true,
    "is_email_follow_up_already_sended": false,
    "customer": { "name": "Budi Santoso", "email": "budi@example.com", "phone": null },
    "store": { "id": "store_example", "unique_id": "store_example", "name": "Example store" },
    "page": null,
    "cart_summary": { "item_quantity": 2, "estimated_total": "200000", "currency": "IDR" },
    "handler": null,
    "source_url": "https://shop.example/checkout",
    "started_at": "2026-09-16T01:00:00Z",
    "last_activity_at": "2026-09-16T01:00:00Z",
    "follow_up_eligible_at": "2026-09-16T01:15:00Z",
    "completed_at": null,
    "order": null,
    "fields": { "shipping_address": "Jl. Merdeka No. 1" },
    "items": [{ "type": "variant", "variant_id": 101, "quantity": 2, "name": "Example item", "unit_price": "100000", "line_total": "200000", "currency": "IDR" }],
    "attribution": { "utm_source": "newsletter" },
    "recovery_url": "https://shop.example/checkout?checkout_intent_prefill_token=cip_...",
    "recovery_url_expires_at": "2026-10-16T01:15:00Z"
  }
}
```

### Delivery and current state

Checkout lifecycle events are saved with the state change and delivered through Scalev's durable webhook delivery flow. Eligible business endpoints and authorized app recipients receive the captured lifecycle data. Business delivery and each app's delivery can have distinct event IDs. A retry of the same event preserves its `unique_id` and snapshot rather than rebuilding it from the buyer's newer input.

Delivery is at least once and order is not guaranteed. A delayed abandoned event may arrive after the buyer resumes or completes checkout. Deduplicate by `unique_id`, then use the merchant detail endpoint before taking an action that depends on current status. Verify the signature over raw bytes and durably accept the event before returning a `2xx` response. See [webhook verification](/docs/verifying-a-webhook-request).

<br />

## Payload structure

All events in Scalev will have the following structure:

| Field       | Description                                                     |
| ----------- | --------------------------------------------------------------- |
| `event`     | Event name, for example: `order.created`, `order.deleted`, etc. |
| `unique_id` | ID of the corresponding webhook event.                          |
| `timestamp` | Timestamp of the corresponding webhook event (ISO 8601 format). |
| `data`      | The actual webhook event data.                                  |

For example:

```json
{
  "event": "order.spam_created",
  "unique_id": "event_I7fkiBF4YksYDsKbVe5ZOEyZ",
  "timestamp": "2025-01-29T20:28:25.046183Z",
  "data": {
    "id": "01948092-9b80-7f91-b23d-1a8686278331",
    "payment_link_id": null,
    "is_from_payment_link": false,
    "order_id": "250130JQHFZG",
    "secret_slug": "WjCc_Jk-EK2F8xLCseNKfjFIaESbm9-W2RZvRaas",
    "status": "pending",
    "is_probably_spam": true,
    "mark_as_spam_by": "ai",
    "draft_time": "2025-01-29T20:28:08Z",
    "pending_time": "2025-01-29T20:28:08Z",
    "confirmed_time": null,
    "in_process_time": null,
    "ready_time": null,
    "shipped_time": null,
    "completed_time": null,
    "rts_time": null,
    "canceled_time": null,
    "closed_time": null,
    "payment_status": "unpaid",
    "unpaid_time": "2025-01-29T20:28:08Z",
    "paid_time": null,
    "conflict_time": null,
    "settled_time": null,
    "business": {
      "username": "username",
      "client_id": "41750fd8-e7e2-4887-b348-04c01a547ae0"
    },
    "store": {
      "name": "Example Store"
    },
    "epayment_provider": null,
    "payment_method": "bank_transfer",
    "financial_entity": {
      "code": "bni",
      "name": "Bank Negara Indonesia"
    },
    "payment_account_holder": "Unreal Person",
    "payment_account_number": "1234567812345678",
    "transferproof_url": "https://cdn.scalev.id/Image/dGONXQPPK_hDCrEL3lfEnOQoPOBwuRUZUUyjxreQCzQ/1738182480347-milkbox.webp",
    "transfer_time": null,
    "final_variants": {
      "Amazing Product": 1
    },
    "total_quantity": 1,
    "gross_revenue": "168724.00",
    "unique_code_discount": "276.00",
    "discount_code_discount": "0.00",
    "net_revenue": "149724.00",
    "product_price": "150000.00",
    "product_discount": "0.00",
    "other_income_name": "Biaya Lainnya",
    "other_income": "0.00",
    "payment_link_income": "0.00",
    "discount_rate": "0.00",
    "cogs": "45095.00",
    "shipping_cost": "19000.00",
    "shipping_discount": "0.00",
    "payment_fee": "0.00",
    "customer_id": 28024,
    "destination_address": {
      "name": "Example Person",
      "phone": "628112345678",
      "email": "testing@example.com",
      "address": "This is not a real address.",
      "subdistrict": "Gayungan",
      "city": "Kota Surabaya",
      "province": "Jawa Timur",
      "postal_code": null,
      "notes": ""
    },
    "origin_address": {
      "address": "This is not a real address.",
      "subdistrict": "Gunung Jati (Cirebon Utara)",
      "city": "Kabupaten Cirebon",
      "province": "Jawa Barat",
      "postal_code": "45151"
    },
    "warehouse": {
      "name": "Example Warehouse",
      "unique_id": "warehouse_FN9odhpi1VOF7FLxMhtiWdJo"
    },
    "product_weight": 500,
    "weight_bump": 0,
    "total_weight": 500,
    "courier_service": {
      "courier": {
        "name": "Ninja Xpress",
        "code": "ninja"
      },
      "name": "Standard",
      "code": "STANDARD"
    },
    "courier_aggregator_code": null,
    "rtsproof_url": null,
    "shipment_receipt": null,
    "shipment_status": null,
    "awb_status": "unavailable",
    "awb_ca_status": "unavailable",
    "notes": "Example notes.",
    "tags": [],
    "orderlines": [
      {
        "quantity": 1,
        "is_inventory": false,
        "weight": 500,
        "product_name": "Amazing Product",
        "variant_unique_id": "variant_Wifko5BIJbnQoo9LPAiJ63Kv",
        "variant_sku": "BCF009",
        "variant_price": "150000.00",
        "variant_cogs": "45095.00",
        "product_price": "150000.00",
        "discount": "0.00",
        "discount_code_discount": "0.00",
        "cogs": "45095.00"
      }
    ],
    "created_at": "2025-01-29T20:28:08Z",
    "last_updated_at": "2025-01-29T20:28:08Z"
  }
}
```
