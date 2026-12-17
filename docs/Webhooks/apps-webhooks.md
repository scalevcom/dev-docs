---
title: "OAuth app webhooks"
excerpt: "Receive webhooks on behalf of businesses that authorize your OAuth app."
deprecated: false
hidden: false
metadata:
  robots: index
---
OAuth apps can receive webhooks on behalf of their users. When a user authorizes your app, Scalev will send webhook events to the URL you specified in your business Webhooks settings. This allows your app to respond to events related to the user's business activities, such as order creation or updates. To use this feature, you must:

* Enable the Webhooks feature on your business and specify the webhook URL and events you want to receive
* Enable the Webhooks feature in your app settings and specify the events you want to receive
* Ensure your apps' requested events are within the specified events in your business settings
* Your users must authorize your app to receive webhooks on their behalf

Scalev signs events sent on behalf of users with **your business Signing Secret**.

* Verify each webhook signature with your own business Signing Secret. Keep each user's credentials private.
* Use the `X-Scalev-App-Id` header to identify which app the event belongs to.
* The same Signing Secret covers all your apps and webhooks for your own business.

## Checkout intent events

OAuth apps can request `checkout_intent.abandoned` and `checkout_intent.completed` through the same webhook-event authorization flow. Add the events to the app request and obtain the merchant's event grant; existing grants are not expanded automatically. Each event is delivered only to eligible configured business endpoints and authorized app recipients. See [webhook events](/docs/webhook-events) for the contactable-only payload and recovery URL contract.

## Subscription events

OAuth apps can request the `subscription.*` events through the same webhook-event authorization flow. Add the events to the app request and obtain the merchant's event grant; existing grants are not expanded automatically. Read and manage the merchant's subscriptions with the `order:list`, `order:read`, and `order:update` scopes. See [How subscriptions work](/docs/subscriptions-overview) for the lifecycle and [webhook events](/docs/webhook-events) for the payloads.
