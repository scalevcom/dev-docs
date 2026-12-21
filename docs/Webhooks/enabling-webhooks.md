---
title: "Enabling Webhooks"
excerpt: "Register a business endpoint, select events and handle the signed test request."
deprecated: false
hidden: false
metadata:
  robots: index
---

Use a business webhook for events in your own business. For other merchants, configure [OAuth app webhooks](/docs/apps-webhooks). Business webhooks require the Basic plan or higher.

## Register an endpoint

1. Open [Settings → Developers → Webhooks](https://app.scalev.com/setting/developers). Store the **Signing Secret** on your server. Use it to [verify each request](/docs/verifying-a-webhook-request), including the test event below.
2. Under **Webhook Endpoints**, choose **Add Endpoint**. You can have up to three business endpoints.
3. In **Webhook Endpoint URL**, enter the final public HTTPS address of your POST handler. It must have a public IPv4 address. Redirects and IPv6-only endpoints are unsupported. For a Scalev App, use a published address. Private Preview requires an access check.
4. Under **Webhook Events**, select the [events](/docs/webhook-events) you need at this endpoint. Leave it **Inactive** and choose **Save Endpoint** if your handler is still in development.
5. When the handler is ready, set the endpoint to **Active** and choose **Save Endpoint**. Scalev sends a signed test request each time you save an active endpoint, including edits.

## Handle the test event

```json
{
  "event": "business.test_event",
  "unique_id": "event_EXAMPLE_UNIQUE_ID",
  "timestamp": "2026-01-15T10:00:00.000000Z",
  "data": {}
}
```

Verify the signature over the raw body, then check `event`. For `business.test_event`, return a `2xx` response such as `204 No Content`. Its `data` is empty. Skip any order or subscription ID checks and grant no access. If the test fails, Scalev doesn’t save the change.

For regular deliveries, store the event before acknowledging it and use `unique_id` to handle duplicates. Choose **Go to Webhook Logs** to inspect delivery attempts.
