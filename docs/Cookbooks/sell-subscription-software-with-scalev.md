---
title: "Sell software by subscription"
excerpt: "Keep access in your app aligned with each buyer’s paid period, plan and renewal status."
deprecated: false
hidden: false
metadata:
  robots: index
---

## Sell with Scalev Apps

Deploy a Worker and [configure your app](/docs/app-users-and-payments) with `STORE_ID` and `MONTHLY_ID` and `YEARLY_ID` for the two recurring variants. Use their unique IDs. The same handler works for a buyer who first purchased on a Scalev checkout page.

A recurring variant starts the existing Scalev subscription flow. The first payment activates the subscription. Buyers pay renewal orders through Scalev. You can skip the webhook and entitlement database steps below when using the binding.

```js
export default {
  async fetch(request, env) {
    const url = new URL(request.url)
    const user = await env.AUTH.getUser(request)
    if (!user) return new Response('Sign in first', { status: 401 })

    const buyer = { storeId: env.STORE_ID, email: user.email }
    const headers = { 'Cache-Control': 'private, no-store' }
    if (request.method === 'GET' && url.pathname === '/account') {
      const access = await env.PAYMENTS.access(buyer)
      const active = access.hasAnyVariant([env.MONTHLY_ID, env.YEARLY_ID])
      return Response.json({ active }, { headers })
    }

    if (request.method !== 'POST' || url.pathname !== '/buy') {
      return new Response('Unknown route', { status: 404 })
    }
    if (request.headers.get('Origin') !== url.origin) {
      return new Response('Invalid origin', { status: 403 })
    }
    const form = await request.formData()
    const name = String(form.get('name') ?? '').trim()
    if (!name) return new Response('Name required', { status: 400 })
    const order = await env.PAYMENTS.checkout({
      storeId: buyer.storeId,
      variantId: form.get('plan') === 'yearly' ? env.YEARLY_ID : env.MONTHLY_ID,
      customer: { name, email: buyer.email },
      returnPath: '/account'
    })
    return Response.redirect(order.paymentUrl || new URL('/account', url).href, 303)
  }
}
```

Submit a same-origin form with `name` and `plan` set to `monthly` or `yearly` to `POST /buy`. Prevent duplicate submits. If checkout times out, check the order before trying again. The return page checks access from Scalev, so a buyer cannot unlock the app by visiting the URL.

If you already manage accounts, replace `env.AUTH.getUser(request)` with your verified server session lookup. Reject unverified sessions. A matching current customer email grants access even if the buyer registered later. Keep the email out of the form.

### Manage a subscription

In a signed-in account handler, use the same `buyer` from the session. Pass `nextCursor` as `cursor` for the next page. Display the renewal PayLink only when Scalev supplies one.

```js
const page = await env.PAYMENTS.subscriptions(buyer)
const plans = page.data.map(plan => ({
  id: plan.id,
  variants: plan.items.map(item => item.variantId),
  status: plan.status,
  pay: plan.renewal?.paymentUrl ?? plan.activationPaymentUrl
}))
```

For a confirmed same-origin POST, call `await env.PAYMENTS.cancelSubscription({ ...buyer, subscriptionId })` or `await env.PAYMENTS.resumeSubscription({ ...buyer, subscriptionId })`. Render the returned state. Use `subscription` with the same arguments for details. Let Scalev decide when access ends and which actions remain available.

For item actions pass `{ ...buyer, itemId }` to `getUpgradeVariants`, `getDowngradeVariants`, `cancelSubscriptionItem`, `resumeSubscriptionItem`, `cancelUpgrade` or `cancelDowngrade`. Add `variantId` from an available option to `upgradeSubscriptionItem` or `downgradeSubscriptionItem`. Use Production for these existing subscription actions. Preview simulates the initial purchase only.

## What you will build outside Scalev Apps

Use this cookbook when your web app is already running and you want Scalev to sell recurring access to it, such as a monthly or yearly plan. Scalev hosts the checkout, collects the first payment and every renewal, and tells your app when a subscription starts, renews, and ends. Your app remains responsible for accounts, entitlements, login, and access control.

Read [How subscriptions work](/docs/subscriptions-overview) first. It defines the statuses, the renewal timeline, and the limits this cookbook relies on. For permanent access paid once, use [Sell software for a one-time payment](/docs/sell-one-time-software-with-scalev) instead.

One fact shapes the whole integration: Scalev does not charge the buyer automatically. Before each period ends, Scalev creates a renewal order and the buyer pays it. A subscription whose renewal is not paid by the end of the period expires.

## Before you start

You need:

- A Scalev account and business.
- A Scalev plan supporting webhooks, currently Basic or above. See [Enable webhooks](/docs/enabling-webhooks).
- A payment gateway that has completed its required verification, with at least one method that is eligible for PayLink. Renewal orders are always paid through PayLink.
- An HTTPS webhook endpoint in your app.
- A business API key, or an OAuth access token, with the `order:list`, `order:read`, and `order:update` scopes, plus `order:change_status` if your app cancels abandoned first orders through the API. See [Choose an auth method](/docs/authentication-with-api-key).
- Durable storage for webhook events, subscriptions, entitlements, and email jobs.
- A public HTTPS success page in your app, for example `https://app.example.com/payment/success`.

## How it works

1. The buyer opens a Scalev Sales Page or Checkout Page for one of your plans.
2. The buyer submits the checkout form and pays on the PayLink page.
3. Scalev starts the subscription and sends `subscription.activated` to your app.
4. Your app creates the account, grants access until the end of the paid period, and emails a one-time set-password link.
5. About seven days before the period ends, Scalev creates a renewal order. Your app reminds the buyer and links to the payment page.
6. The buyer pays. When the period ends, Scalev starts the next one and sends `subscription.renewed`. Your app extends access.
7. If the buyer does not pay, Scalev sends `subscription.expired` and your app removes access.

Subscription webhook events are the source of truth for access. A browser redirect is only navigation and must never grant access.

## 1. Create the plans

In Scalev, create one product for your app and one variant for each plan you sell.

- Set the product type to **Digital**.
- Set **Tipe Akses** to **Recurring**.
- Set **Periode Tagihan** to the length of one period: a number and **Day**, **Week**, **Month**, or **Year**. A period in days must be at least 7.
- Set the price charged for each period.
- Disable Scalev file, link, and LMS delivery when access lives entirely in your external app.
- Add the product to the store used by the checkout.

Put plans that a buyer can switch between, such as Basic and Pro, in the same product as separate variants. A buyer can hold one subscription per product at a time, and plan changes move between variants of one product.

Record each variant's `unique_id` (`variant_...`). Your app maps this value to an internal plan. Do not map by display name because you can rename a variant. [Sell software for a one-time payment](/docs/sell-one-time-software-with-scalev) shows where to find the value in the dashboard and through the API.

The price of a subscription is fixed when it starts. If you change a variant's price later, existing subscriptions keep renewing at their original `unit_price` and only new subscriptions use the new price.

## 2. Configure the store and PayLink

Open the store and confirm that the product is included. In the store's **Payment Methods** settings, add **PayLink** (`payment_link`) and select the concrete methods buyers may use, as described in step 2 of [Sell software for a one-time payment](/docs/sell-one-time-software-with-scalev).

PayLink matters twice here:

- It is the recommended method for the first order, because the buyer chooses a concrete method on a hosted payment page.
- It is the only method for renewal orders. If the store has no PayLink-eligible method when a renewal is due, Scalev cannot create the renewal order and the subscription expires.

## 3. Build the checkout

Create a Sales Page and a Checkout Page for the store and the recurring variant, following steps 3 and 4 of [Sell software for a one-time payment](/docs/sell-one-time-software-with-scalev). The same settings apply:

- Show the email field and make it required. Scalev sends subscription emails to this address, and your app uses it to find or create the account.
- Keep the quantity at `1` unless you sell seats.
- Turn on **Aktifkan PayLink**.
- Enable **Redirect to a custom URL after payment** and point it to your app's success page.

To offer several plans, let the buyer choose the variant on the Checkout Page, or create one Checkout Page per plan.

You can also create the first order from your own backend with `POST /v3/orders`. An order that contains a recurring variant creates a subscription in the same way. See [Create orders](/docs/creating-orders).

A buyer who already holds an `unactivated` or `active` subscription to the product cannot place a second order for it. Send existing subscribers to renewal or plan change instead of the checkout.

### Handle a checkout the buyer did not finish

That rule also covers a buyer who submitted the checkout and did not pay. Scalev does not cancel an unpaid PayLink order automatically, so its subscription stays `unactivated` and the buyer's next checkout for the product fails. The order stays open even after its PayLink page expires, three days after the order by default, and from then on only your cancellation frees the buyer. Handle this in your app:

1. When `subscription.created` arrives with `status` `unactivated`, store `data.id` with the buyer's email.
2. When that buyer comes back, read `GET /v3/subscriptions/{id}`. While the subscription is `unactivated`, `order_id` is the unpaid first order. Read `GET /v3/orders/{order_id}` and, while the PayLink page is still valid, send the buyer to its `payment_url` instead of a new checkout.
3. Cancel first orders that stay unpaid longer than you allow, for example 24 hours, and always before the PayLink page expires. Use the dashboard or [`POST /v3/orders/change-status`](/reference/changeorderstatus) with the order ID in `ids` and `status` set to `canceled`. Scalev then sends `subscription.activation_failed` and the buyer can order again.

## 4. Choose webhook events

In **Settings → Developers → Webhooks**, [add an endpoint](/docs/enabling-webhooks) for your app. Keep it **Inactive** until you deploy and test your handler.

Under **Webhook Events**, select the subscription events below. The dashboard shows names such as **Subscription Activated**. The handler receives the corresponding code, such as `subscription.activated`.

| Event | Why you need it |
| --- | --- |
| `subscription.created` | Record the subscription and its buyer before payment. Grants access only when `status` is already `active`. |
| `subscription.activated` | Grant access for the first period. |
| `subscription.renewed` | Extend access to the new `current_period_end`. |
| `subscription.expired` | Remove access: the renewal was not paid. |
| `subscription.canceled` | Remove access: a cancellation took effect. |
| `subscription.activation_failed` | Close the pending record: the first order was canceled before payment. |
| `subscription.item_upgraded` | Switch the buyer to the new plan. |
| `subscription.item_revoked`, `subscription.item_reactivated` | Follow access changes you make to one item in the Scalev dashboard. |

Grant or extend access only from subscription events. They identify the subscription, buyer, and plan. Reserve `order.created` and `payment.received` for order and payment workflows.

In every subscription event, `data.id` is the subscription ID and `data.customer.email` is the buyer's email. `subscription.created`, `subscription.activated`, and `subscription.renewed` also carry `data.current_period_end` and `data.subscription_items`, where each item has a `status`, an `entitlement_status`, and `variant.unique_id`. See [Payload example](/docs/payload-example) for each payload.

## 5. Verify and store webhook requests

Scalev signs the exact request body with HMAC-SHA256 and sends the Base64 signature in `X-Scalev-Hmac-Sha256`. Verify the raw bytes before parsing JSON.

The following example runs on a Node.js server with Express. For [Scalev Apps](/docs/apps-runtime#supported-languages-and-frameworks), use a Worker request handler and preserve the raw bytes for signature verification. The handler verifies every signature. It acknowledges the endpoint test immediately and stores regular events in a durable inbox before acknowledging them. Implement `webhookInbox.insert` with your database and add a unique constraint on `event_unique_id`. Implement `isDuplicateKey` to recognize only conflicts on that constraint.

```js
import crypto from "node:crypto";
import express from "express";

const app = express();
const signingSecret = process.env.SCALEV_WEBHOOK_SIGNING_SECRET;

function validScalevSignature(rawBody, receivedSignature) {
  if (!signingSecret || !receivedSignature) return false;

  const expected = crypto
    .createHmac("sha256", signingSecret)
    .update(rawBody)
    .digest();

  let received;
  try {
    received = Buffer.from(receivedSignature, "base64");
  } catch {
    return false;
  }

  return (
    received.length === expected.length &&
    crypto.timingSafeEqual(received, expected)
  );
}

app.post(
  "/webhooks/scalev",
  express.raw({ type: "application/json", limit: "1mb" }),
  async (req, res) => {
    const rawBody = req.body;
    const signature = req.get("X-Scalev-Hmac-Sha256");

    if (!Buffer.isBuffer(rawBody) || !validScalevSignature(rawBody, signature)) {
      return res.sendStatus(401);
    }

    let event;
    try {
      event = JSON.parse(rawBody.toString("utf8"));
    } catch {
      return res.sendStatus(400);
    }

    if (!event?.unique_id || typeof event.event !== "string" || !event.event) {
      return res.sendStatus(400);
    }

    // Scalev sends an empty data object when you save an active endpoint.
    if (event.event === "business.test_event") {
      return res.sendStatus(204);
    }

    if (!event.data?.id) {
      return res.sendStatus(400);
    }

    try {
      await webhookInbox.insert({
        event_unique_id: event.unique_id,
        event_name: event.event,
        scalev_subscription_id: event.event.startsWith("subscription.")
          ? event.data.id
          : null,
        payload: event,
        received_at: new Date()
      });
    } catch (error) {
      if (isDuplicateKey(error, "event_unique_id")) {
        return res.sendStatus(204);
      }

      return res.sendStatus(503);
    }

    return res.sendStatus(204);
  }
);

// Register normal JSON middleware after the raw-body webhook route.
app.use(express.json());
```

Any `2xx` response acknowledges delivery. Scalev retries failed deliveries, so returning success before durable storage can lose provisioning work.

See [Verifying a webhook request](/docs/verifying-a-webhook-request) for the complete signature contract.

## 6. Turn events into access

Use a background worker to process inbox records. Keep the HTTP handler fast.

Store these records:

| Record | Required uniqueness | Purpose |
| --- | --- | --- |
| Webhook inbox | `event_unique_id` | Deduplicate delivery and keep the original event. |
| Scalev subscription | `scalev_subscription_id` | The buyer's email, status, `current_period_end`, `is_cancel_at_period_end`, and the `timestamp` of the newest event applied. |
| Entitlement | `(scalev_subscription_id, variant_unique_id)` | The plan the buyer holds and the time it is paid through. |
| Email outbox | Your idempotency key | Send access and reminder emails reliably after the database commit. |

Apply each event inside one database transaction:

| Event | What your worker does |
| --- | --- |
| `subscription.created` with `status` `unactivated` | Upsert the subscription record. Grant nothing. |
| `subscription.created` with `status` `active` | Handle it as `subscription.activated`. |
| `subscription.activated` | Upsert the subscription record. For each live item in `data.subscription_items`, map `variant.unique_id` to your plan and upsert an entitlement paid through `data.current_period_end`. Create the user if needed and queue the access email. |
| `subscription.renewed` | Rebuild the entitlements from `data.subscription_items`. For each live item, set the plan from its current `variant.unique_id`, because a scheduled plan change is applied at renewal, and set the paid-through time to the new `data.current_period_end`. Remove the entitlement of every item that is no longer live. |
| `subscription.item_upgraded` | Replace the plan on the entitlement that held `data.previous_variant.unique_id` with `data.subscription_item.variant.unique_id`. |
| `subscription.item_revoked` | Suspend the entitlement for `data.subscription_item.variant.unique_id`. |
| `subscription.item_reactivated` | Restore that entitlement. |
| `subscription.canceled` | When `data.status` is `canceled`, remove every entitlement of the subscription and close the record. `data.canceled_items` can be empty in this case. When `data.status` is still `active`, remove only the entitlements for the variants in `data.canceled_items`. |
| `subscription.expired` | Remove every entitlement of the subscription and close the record. |
| `subscription.activation_failed` | Close the pending record. No access was granted. |

A live item has `status` `active`, `pending_upgrade`, or `pending_downgrade`, and an `entitlement_status` other than `revoked`. The two pending statuses mean a plan change is waiting: the buyer keeps the current variant and its access until the change applies. `data.subscription_items` lists every item of the subscription, including items that were canceled or moved to another subscription, so never grant access for an item without this check.

`entitlement_status` exists only in webhook payloads. When you read `GET /v3/subscriptions/{id}`, a live item has `status` `active`, `pending_upgrade`, or `pending_downgrade`, and a revoked item has `status` `revoked`.

`subscription.expired` and `subscription.activation_failed` carry no items. Find the entitlements by `data.id`.

A buyer who changes to a plan with a different billing period moves to a new subscription at the next renewal. You receive `subscription.created` and `subscription.activated` for the new subscription ID, both with `status` `active`, and the old subscription either ends with `subscription.canceled` or renews without the moved item. The rules above handle both sides. Do not treat the new subscription ID as a second purchase.

Follow these rules in the worker:

- **Idempotency.** Delivery is at least once. Skip an event whose `unique_id` is already processed, and make each step an upsert.
- **Order.** Events can arrive late or out of order. Each event's `timestamp` is the time of the change, and its `data` is the subscription as it was at that time. When an event arrives with a `timestamp` older than the newest one you applied to that subscription, do not apply its payload. Read `GET /v3/subscriptions/{id}` and apply the current state instead.
- **Unknown plan.** If `variant.unique_id` has no mapping, quarantine the subscription for manual review instead of guessing.
- **Missing email.** If `data.customer.email` is empty, quarantine it. Make the email field required in the checkout to avoid this.
- **Existing users.** Find the user by normalized email. Do not replace an existing user's password. Grant the entitlement and send a confirmation email instead.
- **New users.** Create a pending account and email a single-use set-password link. Store only a hash of the token and expire it after a short period such as 60 minutes.

Scalev also emails the buyer when the first payment activates the subscription and after each renewal. When the store has a domain, that email links to the subscription in the store's member area. Your access email is separate. Make clear in it which link opens your app.

## 7. Decide when access ends

Remove access when Scalev tells you the subscription ended, not when a clock reaches `current_period_end`.

A renewal that the buyer paid on time still produces `subscription.renewed` only when the period ends, and Scalev processes period ends every few minutes. For a short time around `current_period_end`, a paid subscription can look unpaid in your records.

Use this rule:

1. While you hold an entitlement whose paid-through time is in the future, allow access.
2. When the paid-through time passes without a `subscription.renewed`, `subscription.expired`, or `subscription.canceled` event, keep access for a short buffer, such as one hour, and read `GET /v3/subscriptions/{id}`.
3. Apply what the API returns. `status` `active` with a later `current_period_end` means the renewal went through. `expired` or `canceled` means access ends.

This keeps a paying buyer signed in through the changeover and still closes access when an event is lost.

## 8. Handle renewals

Scalev creates the renewal order about seven days before `current_period_end`, or about three days before when the current period is shorter than 30 days. It counts in calendar days in UTC, so the order appears shortly after 00:00 UTC on that day. The buyer can pay it until `current_period_end`. A payment that arrives after the subscription has expired does not restore it.

No subscription event announces the renewal order. Find it by reading the subscription:

```bash
curl "https://api.scalev.com/v3/subscriptions/{id}" \
  -H "Authorization: Bearer $SCALEV_API_KEY"
```

Inside the renewal window, the response includes the open renewal:

```json
{
  "id": "0199b2f4-6c1e-7a52-9d3b-5e8f1c2a7b40",
  "subscription_id": "SUB-261209KQZRTWA",
  "status": "active",
  "current_period_end": "2027-01-09T03:00:02.000000Z",
  "is_cancel_at_period_end": false,
  "latest_renewal_invoice": {
    "id": "0199d7a1-2b3c-7d4e-8f50-6a7b8c9d0e1f",
    "order_id": "0199d7a1-2f10-7c33-a1b2-c3d4e5f60718",
    "status": "pending",
    "amount": "99000.00",
    "currency": "IDR",
    "created_at": "2027-01-02T00:05:11.482000Z",
    "due_date": "2027-01-09T03:00:02Z",
    "paid_at": null
  }
}
```

The example shows only the fields used here. A `status` of `pending` means the order waits for payment, and `confirmed` means it is paid. A `status` of `scheduled` with `order_id` `null` means Scalev has not created the order. That state normally lasts a moment. Outside the renewal window `latest_renewal_invoice` is `null`.

Read the order to get the buyer's payment page:

```bash
curl "https://api.scalev.com/v3/orders/{order_id}" \
  -H "Authorization: Bearer $SCALEV_API_KEY"
```

`payment_url` in the response is the PayLink page for that renewal order.

A dependable renewal flow in your app looks like this:

1. Run a daily job over entitlements that end within the next eight days.
2. For each one, read the subscription. Skip it when `is_cancel_at_period_end` is `true` or when the renewal `status` is `confirmed`.
3. When the renewal `status` is `pending`, read the order to get its `payment_url`. Read it again each time you show it: when the buyer changes plan before paying, Scalev cancels the renewal order and creates a new one, and the old `payment_url` stops working.
4. Show a renewal banner in your app with the due date and a button that opens `payment_url`, and email the buyer a reminder. Repeat the reminder closer to the due date.
5. After the buyer pays, show the renewal as paid. Keep the current paid-through time until `subscription.renewed` arrives with the new period.

Scalev treats the renewal order like any other order of the store, and the buyer can also pay it from the store's member area. Do not rely on that alone. A buyer who uses your app every day sees your banner first.

If the renewal stays at `scheduled` with `order_id` `null`, Scalev could not create the renewal order. The usual cause is that the store has no PayLink-eligible payment method. Scalev retries a few times within minutes and then stops for the rest of the period, and the subscription expires when the period ends. Alert yourself when your daily job sees this state. After you restore a payment method, cancel the subscription and resume it: a resume inside the renewal window creates the renewal order right away. The cancel drops any plan change that was waiting for the renewal.

Do not cancel a renewal order to reissue it. Scalev does not create another one, and the subscription then expires at the end of the period.

## 9. Let buyers cancel and resume

Add a cancel control to your app's account page and call the API from your server:

```bash
curl -X POST "https://api.scalev.com/v3/subscriptions/{id}/cancel" \
  -H "Authorization: Bearer $SCALEV_API_KEY"
```

The response is the updated subscription. `status` is still `active`, `is_cancel_at_period_end` is `true`, and `canceled_at` is the time access ends. Store these values from the response, because Scalev sends no event for the request. Tell the buyer that access continues until `canceled_at`.

Keep the entitlement until `subscription.canceled` arrives.

To undo the cancellation before it takes effect:

```bash
curl -X POST "https://api.scalev.com/v3/subscriptions/{id}/resume" \
  -H "Authorization: Bearer $SCALEV_API_KEY"
```

Handle these responses:

| Response | Meaning | What to show |
| --- | --- | --- |
| `200` | The request succeeded. | The new state from the response body. |
| `404` | The subscription is not in your business. | A generic error. Check the stored ID. |
| `422` `subscription_not_cancelable` | The subscription is not `active` or is already set to cancel. | Refresh your record from `GET /v3/subscriptions/{id}`. |
| `422` `subscription_not_resumable` | The subscription is not `active` or is not set to cancel. | Refresh your record. If it has ended, offer a new purchase. |
| `400` on resume | Scalev could not resume the subscription, for example because your business no longer sells its product or because the renewal order could not be created. The subscription is unchanged. The reason is in `error`, or in `errors` by field when the renewal order could not be created. | A generic error. Review the reason yourself. The subscription is still `active` and set to cancel, so the buyer cannot buy the product again until it ends. |

Verify in your app that the signed-in user owns the subscription before you call either endpoint. The business credential can act on every subscription of the business.

A subscription that is `canceled` or `expired` cannot be resumed. Send the buyer to the checkout to subscribe again, which creates a new subscription with a new `id`.

## 10. Reconcile with the API

Webhooks are the fast path. Run a scheduled reconciliation as the safety net, for example once a day:

```bash
curl "https://api.scalev.com/v3/subscriptions?status=active&page_size=25" \
  -H "Authorization: Bearer $SCALEV_API_KEY"
```

The response is a page of subscriptions, newest first:

```json
{
  "data": [
    {
      "id": "0199b2f4-6c1e-7a52-9d3b-5e8f1c2a7b40",
      "subscription_id": "SUB-261209KQZRTWA",
      "interval": "month",
      "interval_count": 1,
      "status": "active",
      "current_period_start": "2026-12-09T03:00:02.000000Z",
      "current_period_end": "2027-01-09T03:00:02.000000Z",
      "is_cancel_at_period_end": false,
      "canceled_at": null,
      "customer": {
        "id": 4821,
        "name": "Budi Santoso",
        "email": "budi@example.com"
      },
      "subscription_items": [
        {
          "id": "0199b2f4-6c40-7e11-b2a3-9c8d7e6f5a41",
          "quantity": 1,
          "unit_price": "99000.00",
          "status": "active",
          "variant": {
            "id": 456,
            "unique_id": "variant_Qm3xT7pLk2ZsW9aBcD4eFgHj",
            "name": "Pro Monthly"
          }
        }
      ]
    }
  ],
  "is_paginated": true,
  "has_next": true,
  "has_previous": false,
  "next_cursor": "opaque-token",
  "previous_cursor": null,
  "page_size": 25
}
```

The example omits some fields. Request the next page with the returned cursor until `has_next` is `false`:

```bash
curl "https://api.scalev.com/v3/subscriptions?status=active&page_size=25&next_cursor=opaque-token" \
  -H "Authorization: Bearer $SCALEV_API_KEY"
```

For each subscription, compare the status, `current_period_end`, `is_cancel_at_period_end`, and each item's `variant.unique_id` with your records and repair any difference through the same code path your webhook worker uses. The list does not show whether an item was revoked. Read `GET /v3/subscriptions/{id}` for a subscription whose items you need to check in full. Then check the other direction: for each entitlement you hold that was not in the active list, read `GET /v3/subscriptions/{id}` and remove access when the subscription has ended.

## Test locally

Use a disposable database, a fake email sender and a test signing secret. Send the signed [test event](/docs/enabling-webhooks#handle-the-test-event) to the local endpoint. Expect HTTP 204, no inbox record and no change in access.

For `subscription.activated`, put the [sample payload](/docs/payload-example) in `data`. Include `event`, `unique_id` and `timestamp` at the top level. Sign the exact bytes of the entire body and send it twice. Both deliveries should succeed and leave one inbox record. Change a byte while keeping the old signature. Expect 401 and no new record.

Simulate `subscription.created` followed by `subscription.activated`. Only activation should grant access. Advance your test clock through expiry and confirm the entitlement ends.

## Deploy and verify

Deploy your webhook handler and background worker with a separate test configuration. In the test business, set the endpoint to **Active** and choose **Save Endpoint**. Confirm the signed test succeeds. Trigger a real event in the test business and check the inbox. Private Apps Preview requires an access check before the handler can run. Use a dedicated public test deployment with signature verification enabled.

Test with a non-production business and gateway before launching a campaign. A variant with a 7-day period reaches its renewal window after about four days, which keeps the test short.

Verify all of the following:

- The checkout requires an email and creates an order for the expected recurring variant.
- `subscription.created` arrives with `status` `unactivated` and grants nothing.
- Paying the order produces `subscription.activated`, one user, one entitlement, and one access email.
- Replaying any event does not create another user, entitlement, or email.
- An event that arrives out of order does not move your record backwards.
- An unknown variant or a missing email enters manual review without granting access.
- A checkout left unpaid blocks a second checkout for the same buyer, your app sends the buyer back to the open order's `payment_url` while it is valid, and canceling that order produces `subscription.activation_failed`.
- Inside the renewal window, `GET /v3/subscriptions/{id}` returns `latest_renewal_invoice` with `status` `pending`, and the order's `payment_url` opens the PayLink page.
- Paying the renewal keeps access through the end of the period, and `subscription.renewed` extends the entitlement to the new `current_period_end`.
- Leaving a renewal unpaid produces `subscription.expired` and removes access.
- Canceling from your app keeps access until `canceled_at`, and `subscription.canceled` then removes it.
- Resuming before `canceled_at` restores normal renewal.
- A second cancel request returns `422` with `subscription_not_cancelable`, and your app handles it.
- An upgrade paid by the buyer switches the plan in your app after `subscription.item_upgraded`.
- A scheduled downgrade keeps access on the current plan while the item is `pending_downgrade`, including through a renewal that happens before the change applies.
- A change to a plan with a different billing period keeps access through the renewal and ends with one entitlement under the new subscription ID.
- An item you revoke in the dashboard loses access and does not regain it at the next renewal.
- Your reconciliation job repairs a subscription whose event you deliberately dropped.
- Opening the success page directly does not provision access.

## Before you publish

Use a separate Production signing secret. Check the configured product IDs and success URL. Monitor failed deliveries and email jobs. Keep the following responsibilities clear when you release the integration.

| Scalev | Your app |
| --- | --- |
| Sales Page and Checkout Page | User accounts and authentication |
| Recurring variants and their price | Variant-to-plan mapping |
| First payment and renewal orders through PayLink | Entitlements and the paid-through time |
| Period tracking, expiry, and cancellation at period end | Renewal reminders that link to the payment page |
| Signed subscription webhooks | Idempotent webhook inbox and worker |
| Subscription emails and the member area | Access emails, cancel and resume controls |
| Subscription API for reads, cancel, and resume | Scheduled reconciliation |

This boundary keeps payment verification server-to-server. The buyer can close the browser after paying and still receive access when your webhook worker completes.

If your app provides AI tools, [sell skills over MCP](/docs/sell-mcp-skills) using the access records you just created.
