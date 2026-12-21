---
title: "OAuth app webhooks"
excerpt: "Receive webhooks on behalf of businesses that authorize your OAuth app."
deprecated: false
hidden: false
metadata:
  robots: index
---

To receive events from merchants who install your integration, configure a webhook on the [OAuth app](/docs/authorization-with-o-auth). For your own business’s events, use [business endpoints](/docs/enabling-webhooks).

1. Go to **Settings → Developers → OAuth Apps**. Choose **Create OAuth App** or edit an existing registration.
2. Switch **Webhook Disabled** to **Webhook Enabled**. In **Webhook Endpoint URL**, enter the final HTTPS address of your handler. Use a public IPv4 address and avoid redirects.
3. Select **Webhook Events**. Before saving, make sure the endpoint can accept the [signed test event](/docs/enabling-webhooks#handle-the-test-event) with empty `data`.
4. Ask the merchant to authorize the requested events. You receive only events enabled on the app and approved by that merchant. If you add an event later, request authorization again.

Scalev sends these events to the app’s own endpoint. If you have an older registration without a dedicated endpoint, Scalev uses your active business endpoints subscribed to the event. Disabling a dedicated endpoint stops delivery to it without redirecting events to business endpoints.

For [transactional email](/docs/send-transactional-email#delivery-events), configure the sending business’s own webhook endpoint. Email events go directly to that business.

## Verify deliveries

Use the **Signing Secret** under **Settings → Developers → Webhooks** in the business that owns the OAuth app. The same secret signs that business’s own events and deliveries for its OAuth apps. Keep it separate from the OAuth client secret.

[Verify the signature](/docs/verifying-a-webhook-request) before processing an event. For merchant deliveries, `X-Scalev-App-Id` identifies the OAuth app by client ID.

## Checkout intent events

OAuth apps can request `checkout_intent.abandoned` and `checkout_intent.completed` through the same webhook-event authorization flow. Add the events to the app request and obtain the merchant's event grant. Existing grants are not expanded automatically. Each event is delivered only to eligible configured business endpoints and authorized app recipients. See [webhook events](/docs/webhook-events) for the contactable-only payload and recovery URL contract.

## Subscription events

OAuth apps can request the `subscription.*` events through the same webhook-event authorization flow. Add the events to the app request and obtain the merchant's event grant. Existing grants are not expanded automatically. Read and manage the merchant's subscriptions with the `order:list`, `order:read`, and `order:update` scopes. See [How subscriptions work](/docs/subscriptions-overview) for the lifecycle and [webhook events](/docs/webhook-events) for the payloads.
