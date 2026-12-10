---
title: Subscriptions API, subscription webhook events, and a subscription cookbook
slug: subscriptions-api-events-and-cookbook
type: none
created_at: 2026-12-09T22:00:00+11:00
privacy:
  view: public
---

**You can now read and manage the subscriptions your customers hold on your recurring products with business API keys, OAuth, and Scalev MCP.**

Four endpoints are available: list subscriptions, get one subscription, cancel at the end of the paid period, and resume. They use the existing `order:list`, `order:read`, and `order:update` scopes, so current credentials with those scopes work without changes. Cancel and resume return `422` with `subscription_not_cancelable` or `subscription_not_resumable` when the subscription's state refuses the request.

The nine `subscription.*` webhook events are now documented with their payloads: created, activated, renewed, canceled, expired, activation failed, item upgraded, item revoked, and item reactivated. See [Webhook events](/docs/webhook-events) and [Payload example](/docs/payload-example).

[How subscriptions work](/docs/subscriptions-overview) explains statuses, the renewal timeline, cancellation, plan changes, and limits. Renewals are not charged automatically: Scalev creates a renewal order before each period ends and the buyer pays it through PayLink.

[Sell subscription software with Scalev](/docs/sell-subscription-software-with-scalev) is a complete walkthrough for using Scalev as the billing layer of your own app, from the recurring product to entitlements, renewal reminders, cancellation, and reconciliation.
