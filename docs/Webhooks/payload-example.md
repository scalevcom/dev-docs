---
title: "Payload Example"
excerpt: "Inspect example data payloads for Scalev webhook events."
deprecated: false
hidden: false
metadata:
  robots: index
---
Each example below shows only the `data` field. To test a handler, put the example inside a [webhook event](/docs/webhook-events) with `event`, `unique_id` and `timestamp`, then sign the entire JSON body.

## `order.created`, `order.epayment_created`, `order.spam_created`, `order.updated`

```json
{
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
```

## `order.deleted`

```json
{
  "id": "01948092-9b80-7f91-b23d-1a8686278331",
  "payment_link_id": null,
  "is_from_payment_link": false,
  "order_id": "250128GGVOWU",
  "created_at": "2025-01-28T16:24:44Z",
  "last_updated_at": "2025-01-28T16:28:06Z"
}
```

## `order.payment_status_changed`

```json
{
  "id": "01948092-9b80-7f91-b23d-1a8686278331",
  "payment_link_id": null,
  "is_from_payment_link": false,
  "order_id": "250128GGVOWU",
  "business": {},
  "is_probably_spam": false,
  "mark_as_spam_by": null,
  "created_at": "2025-01-28T16:24:44Z",
  "last_updated_at": "2025-01-28T16:27:46Z",
  "payment_status": "paid",
  "payment_account_id": 1,
  "epayment_provider": null,
  "payment_method": "bank_transfer",
  "financial_entity": {
    "code": "bni",
    "name": "Bank Negara Indonesia"
  },
  "payment_account_holder": "Test Account",
  "payment_account_number": "12345",
  "transferproof_url": "",
  "pg_payment_info": null,
  "pg_reference_id": null,
	"pg_paid_info": null,
  "unpaid_time": "2025-01-28T16:27:46Z",
  "paid_time": "2025-01-28T16:27:14Z",
  "conflict_time": null,
  "settled_time": null,
  "transfer_time": "2025-01-27T17:00:00Z",
  "payment_status_history": [
    {
      "at": "2025-01-28T16:27:46Z",
      "by": {
        "avatar": "",
        "email": "testing@gmail.com",
        "name": "User Testing"
      },
      "status": "unpaid"
    },
    {
      "at": "2025-01-28T16:27:14Z",
      "by": {
        "avatar": "",
        "email": "testing@gmail.com",
        "name": "User Testing"
      },
      "status": "paid"
    }
  ]
}
```

## `payment.received`, `payment.failed`

These stable payment events use the same `data` shape as
`order.payment_status_changed` above.

- `payment.received` has `payment_status` set to `paid` or `settled`.
- `payment.failed` has `payment_status` set to `conflict`.
- The payload includes `id` for correlation and a `customer` object, but it does
  not include `orderlines`.

Subscribe to `order.created` and persist its `orderlines` when you need to map a
successful payment to purchased `variant_unique_id` values.

## `order.status_changed`

```json
{
  "id": "01948092-9b80-7f91-b23d-1a8686278331",
  "payment_link_id": null,
  "is_from_payment_link": false,
  "order_id": "250128GGVOWU",
  "status": "canceled",
  "draft_time": "2025-01-28T16:24:44Z",
  "pending_time": "2025-01-28T16:27:51Z",
  "confirmed_time": "2025-01-28T16:26:44Z",
  "in_process_time": null,
  "ready_time": null,
  "shipped_time": null,
  "completed_time": null,
  "rts_time": null,
  "canceled_time": "2025-01-28T16:27:54Z",
  "closed_time": null,
  "created_at": "2025-01-28T16:24:44Z",
  "last_updated_at": "2025-01-28T16:27:54Z"
}
```

## `subscription.created`, `subscription.activated`, `subscription.renewed`

These events carry the subscription with its period and items. `id` is the subscription ID used by `GET /v3/subscriptions/{id}`. Map `subscription_items[].variant.unique_id` to a plan in your own system. The list holds every item of the subscription, including items that have stopped, so grant access only for an item whose `status` is `active`, `pending_upgrade`, or `pending_downgrade` and whose `entitlement_status` is not `revoked`. The two pending statuses mean a plan change is waiting and the item still gives access.

In `subscription.created`, `status` is `unactivated` and the period fields are `null` until the first order is paid. In `subscription.renewed`, the period fields describe the new period.

```json
{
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
  "store": {
    "name": "Example Store"
  },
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
```

## `subscription.canceled`

Sent when a cancellation takes effect. `canceled_items` lists the items that stopped, in the same shape as `subscription_items` above. `status` is `canceled` when the whole subscription ended. `canceled_items` is empty when a plan change moved the last item to a new subscription.

```json
{
  "id": "0199b2f4-6c1e-7a52-9d3b-5e8f1c2a7b40",
  "subscription_id": "SUB-261209KQZRTWA",
  "status": "canceled",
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
  "activated_at": "2026-12-09T03:00:02.000000Z",
  "canceled_at": "2027-01-09T03:00:02.000000Z",
  "expired_at": null,
  "is_cancel_at_period_end": true,
  "canceled_items": [
    {
      "id": "0199b2f4-6c40-7e11-b2a3-9c8d7e6f5a41",
      "quantity": 1,
      "unit_price": "99000.00",
      "currency": "IDR",
      "status": "canceled",
      "variant_id": 456,
      "product_id": 731,
      "orderline_id": "0199b2f4-5d02-7b8a-9c1d-2e3f4a5b6c7d",
      "license_id": null,
      "entitlement_id": "0199b2f4-6c55-7f20-8a9b-0c1d2e3f4a5b",
      "entitlement_status": "canceled",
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
  "updated_at": "2027-01-09T03:02:41.000000Z"
}
```

## `subscription.expired`, `subscription.activation_failed`

These events carry status fields only. Find the affected access in your system by `id`.

```json
{
  "id": "0199b2f4-6c1e-7a52-9d3b-5e8f1c2a7b40",
  "subscription_id": "SUB-261209KQZRTWA",
  "status": "expired",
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
  "activated_at": "2026-12-09T03:00:02.000000Z",
  "canceled_at": null,
  "expired_at": "2027-01-09T03:02:41.000000Z",
  "is_cancel_at_period_end": false,
  "inserted_at": "2026-12-09T02:55:10.214000Z",
  "updated_at": "2027-01-09T03:02:41.000000Z"
}
```

In `subscription.activation_failed`, `status` is `failed` and `activated_at` is `null`.

## `subscription.item_upgraded`, `subscription.item_revoked`, `subscription.item_reactivated`

These events carry `status` and the changed item in `subscription_item`. `subscription.item_upgraded` also carries `previous_variant`, the variant the item had before the upgrade. The other two events omit it.

```json
{
  "id": "0199b2f4-6c1e-7a52-9d3b-5e8f1c2a7b40",
  "subscription_id": "SUB-261209KQZRTWA",
  "status": "active",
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
  "subscription_item": {
    "id": "0199b2f4-6c40-7e11-b2a3-9c8d7e6f5a41",
    "quantity": 1,
    "unit_price": "199000.00",
    "currency": "IDR",
    "status": "active",
    "variant_id": 457,
    "product_id": 731,
    "orderline_id": "0199b2f4-5d02-7b8a-9c1d-2e3f4a5b6c7d",
    "license_id": null,
    "entitlement_id": "0199b2f4-6c55-7f20-8a9b-0c1d2e3f4a5b",
    "entitlement_status": "active",
    "variant": {
      "id": 457,
      "unique_id": "variant_Hs8dR2vNc6YtB1mKq4JzLx0P",
      "name": "Business Monthly",
      "sku": null,
      "product_name": "Example App",
      "price": "199000.00",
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
  },
  "previous_variant": {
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
  },
  "inserted_at": "2026-12-09T02:55:10.214000Z",
  "updated_at": "2026-12-20T07:14:09.000000Z"
}
```
