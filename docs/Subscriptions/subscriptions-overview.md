---
title: "How subscriptions work"
excerpt: "Understand how Scalev creates, renews, cancels, and reports the recurring products you sell to your own customers."
deprecated: false
hidden: false
metadata:
  robots: index
---
A subscription in this guide is a recurring product that you sell to your own customers through Scalev, such as monthly access to your app. It is not the Scalev plan your business pays for.

Scalev sells the plan, collects each payment, tracks the period the buyer has paid for, and tells your system what changed. Your system decides what a paid period unlocks.

To build a complete integration, follow [Sell subscription software with Scalev](/docs/sell-subscription-software-with-scalev).

## What Scalev does

- Creates a subscription when an order contains a recurring variant.
- Starts the first period when that order is paid.
- Creates a renewal order before each period ends and collects its payment through PayLink.
- Emails the buyer when the subscription becomes active and after each renewal.
- Ends the subscription when a renewal is not paid, or when a requested cancellation takes effect.
- Sends a signed webhook event for each of these changes.

Scalev does not store a payment method and does not charge the buyer automatically. The buyer pays every renewal order. Plan your product around that: a renewal is a payment request with a deadline, not a card charge.

## Concepts

| Term | Meaning |
| --- | --- |
| Recurring variant | A product variant with **Tipe Akses** set to **Recurring** and a billing period. One recurring variant is one plan. Its `unique_id` (`variant_...`) is the stable key for the plan. |
| Subscription | One buyer's agreement for one billing period length in one store. It has an `id` (a UUID) and a human-readable `subscription_id` such as `SUB-261209KQZRTWA`. |
| Subscription item | One recurring variant inside a subscription, with its `quantity` and the `unit_price` charged each period. |
| Period | The time the buyer has paid for, from `current_period_start` to `current_period_end`. |
| Renewal order | A normal Scalev order that pays for the next period. |

An order with recurring variants of different period lengths creates one subscription for each length. For example, an order with a monthly variant of one product and a yearly variant of another product creates two subscriptions. One order cannot contain two recurring variants of the same product.

## Statuses

| Status | Meaning | Final |
| --- | --- | --- |
| `unactivated` | The first order exists but is not paid. `current_period_start` and `current_period_end` are `null`. | No |
| `active` | The buyer has paid for the current period. | No |
| `canceled` | A requested cancellation took effect. | Yes |
| `expired` | The period ended and the renewal order was not paid. | Yes |
| `failed` | The first order was canceled before it was paid, so the subscription never started. | Yes |

A subscription never returns from a final status. A buyer whose subscription is `canceled`, `expired`, or `failed` subscribes again with a new order, which creates a new subscription with a new `id`.

A subscription that is set to cancel stays `active` until the period ends. Check `is_cancel_at_period_end` to tell it apart from one that will renew.

## First payment

1. The buyer submits an order that contains a recurring variant. Scalev creates the subscription as `unactivated` and sends `subscription.created`.
2. The buyer pays the order. Scalev sets the status to `active`, starts the period, and sends `subscription.activated`.
3. Scalev emails the buyer a confirmation. See "What the buyer sees" below.

The period starts when Scalev confirms the payment, not when the order is created. A one-month subscription confirmed on 9 December at 10:00 runs until 9 January at 10:00. With a payment method that you confirm yourself, such as a bank transfer, the period starts when you confirm the order.

If the order is already paid when Scalev creates the subscription, the subscription starts as `active` and `subscription.created` is the only event you receive for it. Treat `subscription.created` with `status` set to `active` the same way as `subscription.activated`. Scalev sends no activation email in this case.

Scalev holds back `subscription.created` for an order that it flags as probable spam, and sends the event when you mark the order as not spam.

### When the first order is not paid

If the first order is canceled before it is paid, the subscription becomes `failed` and Scalev sends `subscription.activation_failed`. The order is canceled in one of these ways:

- You cancel it.
- You switch it to another payment method. Scalev cancels the order and creates a replacement order, which creates a new subscription.
- The store's automatic cancellation of unpaid orders cancels it.

A PayLink order cannot be switched, and automatic cancellation skips it. An unpaid PayLink order stays open, and its subscription stays `unactivated`, until you cancel it. The buyer can still pay it until its PayLink page expires: three days after the order by default, or after the store's automatic expiry period when that is turned on. After that the buyer cannot pay it, and only your cancellation ends it. For as long as the subscription stays `unactivated`, the same customer cannot place another order for that product.

While a subscription is `unactivated`, `order_id` in `GET /v3/subscriptions/{id}` is the ID of the unpaid first order. Use it to read the order's `payment_url` and send the buyer back to pay while the page is still valid, or to cancel an order the buyer abandoned.

## Renewal

Scalev prepares each renewal ahead of time:

1. **Renewal order.** About seven days before `current_period_end`, Scalev creates a renewal order for the same items. When the current period is shorter than 30 days, it does this about three days before the end. The order uses the `payment_link` payment method, so the buyer pays on a PayLink page with any method that is eligible there.
2. **Deadline.** The buyer can pay the renewal order until `current_period_end`. A payment that arrives after the subscription has expired does not restore it.
3. **Paid.** The next period starts at the moment the current one ends, so the buyer loses no time by paying early. Scalev sends `subscription.renewed` when the new period starts, not when the order is paid. `current_period_start` and `current_period_end` in that event describe the new period.
4. **Not paid.** When the period ends without a paid renewal, Scalev sets the status to `expired` and sends `subscription.expired`. There is no grace period and no retry.

Scalev checks for due renewals and ended periods every few minutes. Expect `subscription.renewed` and `subscription.expired` within several minutes of `current_period_end`, not at the exact second.

Scalev counts the lead time in whole calendar days, not hours, so the renewal order appears roughly seven to eight days before `current_period_end`, or three to four days with the short lead. The 30-day test uses the real length of the current period, so a four-week period, or a monthly period that is shorter than 30 days because it includes the end of February, gets the three-day lead.

A renewal order is a normal order. It also produces `order.created` when Scalev creates it and `payment.received` when the buyer pays it. Those order events do not name the subscription. To find the renewal order of a subscription, read `latest_renewal_invoice` from `GET /v3/subscriptions/{id}`:

| Field | Meaning |
| --- | --- |
| `order_id` | ID of the renewal order, or `null` while `status` is `scheduled`. Read the order with `GET /v3/orders/{id}`; its `payment_url` is the PayLink page for the buyer. |
| `status` | `scheduled`: Scalev has not created the order. `pending`: the order waits for payment. `confirmed`: the order is paid and the next period starts when the current one ends. |
| `amount`, `currency` | Order total. |
| `due_date` | Payment deadline, equal to `current_period_end`. |
| `paid_at` | Time of payment, or `null`. |

`latest_renewal_invoice` is `null` outside the renewal window.

Each renewal charges the `unit_price` stored on the subscription item when the subscription was created. Changing the variant's price later affects new subscriptions only.

Renewal orders need PayLink. Scalev can create a renewal order only when the store has a payment method that is eligible for PayLink: one of the methods you selected for PayLink in the store, or any eligible method of the business when the store selects none. If there is none when the renewal is due, Scalev does not create the order. It retries a few times within minutes and then stops for the rest of the period. `latest_renewal_invoice` then stays at `status` `scheduled` with `order_id` `null`, and the subscription expires at the end of the period. Keep at least one PayLink-eligible method enabled for as long as you have active subscriptions.

To create the order after you restore a payment method, cancel the subscription and then resume it. A resume inside the renewal window creates the renewal order right away. The cancel also drops any plan change that is waiting for the renewal, so the buyer has to request it again.

Canceling a renewal order does not create another one. The subscription then expires at the end of the period.

## Cancel and resume

A cancellation never ends access immediately. It stops the next renewal.

When you or the buyer cancel an `active` subscription:

- `status` stays `active`.
- `is_cancel_at_period_end` becomes `true`.
- `canceled_at` is set to the time the subscription will stop. This is `current_period_end`, or the end of the next period when the buyer has already paid the renewal.
- Scalev cancels an unpaid renewal order and creates no new one.
- Scalev drops any upgrade or downgrade that is waiting for the renewal. Resuming does not restore it.
- No webhook event is sent at this point.

When `canceled_at` is reached, Scalev sets the status to `canceled` and sends `subscription.canceled`. The event lists the items that stopped in `canceled_items`.

Until then, you or the buyer can resume the subscription. Resuming clears `is_cancel_at_period_end` and `canceled_at`. If the subscription is already inside its renewal window, Scalev creates the renewal order right away. Resuming does not send a webhook event either.

Because cancel and resume requests send no event, read the subscription after you call them, or use the response body, which is the updated subscription.

## Plan changes

A buyer can move a subscription item to another recurring variant of the same product from the member area, and you can do the same from the dashboard. An upgrade moves to a variant with a higher price and a downgrade to one with a lower price. A variant with the same price is not offered.

- **Upgrade to a variant with the same billing period.** Scalev creates an order for the price difference, prorated over the time left in the period. The buyer can pay it for three hours, or until `current_period_end` when that comes first. When it is paid, the item switches to the new variant and Scalev sends `subscription.item_upgraded` with the new item in `subscription_item` and the old variant in `previous_variant`. The difference is taken from the price the buyer pays for the item, which can differ from the variant's current price. What happens to the renewal depends on its state:
  - **No renewal order yet.** The upgrade order covers the current period. If it is paid, the renewal order Scalev creates later charges the new variant. If it is still unpaid when Scalev creates the renewal order, Scalev cancels the upgrade and the renewal charges the current variant.
  - **Renewal order not paid.** Scalev cancels the renewal order and creates a new one at the new variant's price, so the upgrade order covers only the current period. The old renewal order's `payment_url` stops working. If the buyer pays the new renewal but not the upgrade order, the item keeps its current variant until the period ends and then moves to the new one. If you or the buyer cancel the upgrade while the new renewal is unpaid, Scalev creates the renewal again at the current variant's price.
  - **Renewal already paid.** The upgrade order also contains the price difference for the next period, so the next period costs the new variant's price in total.
- **Downgrade, or any change to a variant with a different billing period.** The change waits for the end of the period and is applied with the next renewal. The renewal order charges the new variant, and `subscription.renewed` carries the new variant. If the buyer asks for the change after paying the renewal order, it waits one more period: the coming renewal keeps the current variant. An upgrade of a product you resell for another business also waits for the renewal.

While a change waits, the item keeps its current variant and its access, and its `status` is `pending_downgrade` or `pending_upgrade`. An immediate upgrade shows `pending_upgrade` until its order is paid.

When the new variant has a different billing period, the item leaves the old subscription at that renewal and a new subscription starts for the new period length. You receive `subscription.created` and then `subscription.activated` for the new subscription, both with `status` set to `active`. For the old subscription:

- If it has no items left, it becomes `canceled` and you receive `subscription.canceled` with an empty `canceled_items`.
- If it keeps other items, it renews as usual. Its `subscription.renewed` lists the moved item with `status` set to `canceled`.

After any of these events, take the plan from `variant.unique_id` of each subscription item instead of assuming the plan the buyer started with.

You can also withdraw and restore a buyer's access to one item from the dashboard without changing the period. Scalev sends `subscription.item_revoked` and `subscription.item_reactivated`.

## What the buyer sees

- **Emails.** Scalev emails the buyer when the first payment activates the subscription, after each renewal, and after an immediate upgrade. The email names the plan and the date the period ends, and shows the price when it is above zero. When the store has a domain, the email links to the subscription in the member area. A buyer who has not set a password yet also receives a generated one. Scalev sends no email to a buyer without an email address, for a subscription that starts as `active` because its order was already paid, or for the new subscription that a billing-period change creates.
- **Member area.** A store with a domain has a member area at `https://{store domain}/member`. A signed-in buyer can see their subscriptions, pay an open renewal order, cancel, resume, and change plan there.
- **Dashboard.** You manage every subscription under **Subscriptions** in the Scalev dashboard.

To build these buyer screens in your own storefront instead, use the customer subscription endpoints described in [Build a browser-only storefront](/docs/build-a-browser-only-storefront).

## Limits

- Prices are in IDR.
- A recurring variant cannot be a physical product.
- A billing period counted in days must be at least 7 days. Periods counted in weeks, months, or years have no minimum.
- A customer can hold one subscription per product at a time. A new order for the same product is rejected while that customer's subscription to it is `unactivated` or `active`. This includes a subscription left `unactivated` by an unpaid first order.
- Renewals are paid by the buyer through PayLink. Scalev does not charge a saved payment method.
- An unpaid renewal ends the subscription at the end of the period. There is no grace period.

## Read and manage subscriptions through the API

These endpoints accept a business API key or an OAuth access token. Call them from your server, never from a browser.

| Endpoint | Scope | Use |
| --- | --- | --- |
| `GET /v3/subscriptions` | `order:list` | List the subscriptions of your business, newest first. Filter by `status`, `customer_id`, `store_id`, or `product_id`. |
| `GET /v3/subscriptions/{id}` | `order:read` | Read one subscription with its items, recent actions, and `latest_renewal_invoice`. |
| `POST /v3/subscriptions/{id}/cancel` | `order:update` | Set an active subscription to stop at the end of the paid period. |
| `POST /v3/subscriptions/{id}/resume` | `order:update` | Undo a cancellation that has not taken effect. |

`{id}` is the subscription's UUID `id`, not the `SUB-...` reference.

The list uses cursor pagination with at most 25 rows per page. Pass `next_cursor` from one response as the `next_cursor` query parameter of the next request. A filter accepts one value or several separated by commas:

```bash
curl "https://api.scalev.com/v3/subscriptions?status=active&page_size=25" \
  -H "Authorization: Bearer $SCALEV_API_KEY"
```

Cancel and resume take no request body and return the updated subscription:

```bash
curl -X POST "https://api.scalev.com/v3/subscriptions/{id}/cancel" \
  -H "Authorization: Bearer $SCALEV_API_KEY"
```

| Response | Meaning |
| --- | --- |
| `404` | No subscription with this `id` exists in your business. |
| `422` with `error_code` `subscription_not_cancelable` | The subscription is not `active`, or it is already set to cancel. |
| `422` with `error_code` `subscription_not_resumable` | The subscription is not `active`, or it is not set to cancel. |
| `422` on the list | A filter value could not be read, such as an unknown `status`. |
| `400` on resume | Scalev could not resume the subscription, for example because your business no longer sells its product or because the renewal order could not be created. The subscription is unchanged. The reason is in `error`, or in `errors` by field when the renewal order could not be created. |

See the [Subscriptions API reference](/reference/listsubscriptions) for every field.

## Webhook events

| Event | Sent when | `data` contains |
| --- | --- | --- |
| `subscription.created` | An order created the subscription. | The subscription with its items. |
| `subscription.activated` | The first order was paid and the first period started. | The subscription with its items. |
| `subscription.renewed` | A paid renewal started a new period. | The subscription with its items and the new period. |
| `subscription.canceled` | A cancellation took effect, or a plan change moved the last item to a new subscription. | Status fields and `canceled_items`. |
| `subscription.expired` | The period ended without a paid renewal. | Status fields. |
| `subscription.activation_failed` | The first order was canceled before it was paid. | Status fields. |
| `subscription.item_upgraded` | The buyer paid for an immediate upgrade. | `status`, `subscription_item`, and `previous_variant`. |
| `subscription.item_revoked` | You withdrew access to one item. | `status` and `subscription_item`. |
| `subscription.item_reactivated` | You restored access to one item. | `status` and `subscription_item`. |

`subscription_items` in the first three events lists every item of the subscription, including items that have stopped. In these events, an item gives access when its `status` is `active`, `pending_upgrade`, or `pending_downgrade` and its `entitlement_status` is not `revoked`. An item with a plan change waiting is `pending_upgrade` or `pending_downgrade` and still gives access.

The API shows the same thing differently. In `GET /v3/subscriptions/{id}`, a revoked item has `status` `revoked` and there is no `entitlement_status`. `GET /v3/subscriptions` shows each item's `status` without revocation, so read the single subscription when you need to know whether an item was revoked.

No event is sent when a cancellation is requested or resumed, when a renewal order is created, or when a downgrade is scheduled.

Subscription events are the signal for granting and removing access. Order and payment events do not say which subscription an order belongs to.

Select the events under **Settings > Developers > Webhooks**. See [Webhook events](/docs/webhook-events) for delivery rules and [Payload example](/docs/payload-example) for each payload.
