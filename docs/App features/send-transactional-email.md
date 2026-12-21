---
title: "Send transactional email"
excerpt: "Send a message from your app, test delivery in Preview and respond to delivery events."
deprecated: false
hidden: false
metadata:
  robots: index
---

## Send from an app

Use the server-side `EMAIL` binding in a Worker fetch handler, in a scheduled handler, or as `this.env.EMAIL` during the main App Durable Object's fetch. Scalev supplies the business, app and environment. Scalev manages provider credentials. Keep them out of app secrets. Authenticate the initiating user, check the recipient belongs to the action and rate-limit public forms. Keep the same idempotency key when retrying the same request.

```js
const receipt = await env.EMAIL.send({
  to: booking.email,
  subject: "Booking confirmed",
  text: "Your booking is confirmed.",
  idempotencyKey: "booking-confirmed-" + booking.id
})
```

Render your own HTML. Supply `html`, `text` or both. Optional fields are `replyTo`, `from` and `scheduledAt` (a future ISO timestamp within seven days in Production). Send to one recipient at a time. Save the returned `id` to connect subsequent delivery events. A queued message can still bounce.

- Local development simulates delivery on your computer. Hosted Preview and the editor capture messages in **Apps → your app → Email → Preview** for 24 hours. Reading this inbox requires the `hosted_app:email:read` dashboard permission. Test messages stay inside Scalev and cost zero credits and zero Volt. Use immediate delivery in Preview.
- Production sends real mail. Omit `from` to use `noreply@send.scalev.app`, limited to 25 real recipients per business per UTC day across all apps and API keys. Each real recipient uses one available SES credit or 4 Volt, unless billing is exempt.
- To use `Bookings <hello@mail.example.org>`, open **Apps → your app → Email**. Under **Domain pengirim**, choose **Tambah domain**. Enter a sender name and `mail.example.org`, add the CNAME records shown for the domain and choose **Periksa DNS** to verify them. You need permission to list and create sender identities and a free domain slot. The same identity works across Mailev and every app in the business. The verified sender allowance starts at 1,000 recipients per business per UTC day.
- Use `delivered@scalev.test`, `bounced@scalev.test` and `complained@scalev.test` for free simulations. Inspect the timeline in logs. Simulations keep suppression lists intact and isolate test events from Production callbacks.

Export a named handler from your main server module to receive your own app's Production events. Apply side effects once per event ID and acknowledge each duplicate. Use `event.data.id` for the email ID.

```js
export async function onEmailEvent(event, env) {
  if (event.type === "email.bounced") {
    await flagFailedDelivery(env, event.data.id, event.id)
  }
}
```

The handler receives events only for the app and environment that sent the email. Each invocation counts as one [hosting request](/docs/apps-hosting-billing). Email delivery charges are separate. Your business can also subscribe to email events through [business webhooks](/docs/enabling-webhooks). Use an authenticated session to verify identity. Treat email opens as engagement signals only.

## Send from your own server

Your business must have **Apps** enabled to use the email API. Use a restricted API key with the `email:send` scope. Scalev routes direct API requests to the business associated with your key. Use `scalev email logs` or `GET /v3/emails` for those messages. The Email tab in Apps shows only the selected app’s messages. This example simulates delivery.

```sh
curl --fail-with-body https://api.scalev.com/v3/emails \
  -H "Authorization: Bearer $SCALEV_API_KEY" \
  -H "Idempotency-Key: welcome-42" \
  -H "Content-Type: application/json" \
  -d '{"to":"delivered@scalev.test","subject":"Welcome","text":"Hello"}'
```

A successful request returns HTTP 202 with an email ID. Reusing a key with different content returns HTTP 409. To submit a batch, post an object with an `emails` array of up to 100 messages to `/v3/emails/batch`. The API fields for replies and scheduling are `reply_to` and `scheduled_at`. A failed validation rejects the whole batch. Cancel a scheduled message with `POST /v3/emails/{id}/cancel` before dispatch begins.

Read a timeline with `GET /v3/emails/{id}` or list messages with `GET /v3/emails?include=events`. Production history covers 30 days of metadata. Scalev removes the body after handoff. If you see `outcome_unknown`, wait for a provider update. Resending with a new key can deliver a duplicate.

## Work from the CLI or MCP

For a first run, see [Test transactional email](/docs/scalev-cli-workflows#test-transactional-email). Use `scalev auth whoami` to check your sign-in address. The [email commands](/docs/scalev-cli-commands#transactional-email) send and manage business messages.

Select the same business in the CLI and MCP. Identity management uses the business's email identity permissions. The email identity limit follows the plan's custom domain limit with a separate count. Free includes zero custom sender slots. Deleting an identity in the dashboard affects every app and Mailev.

```sh
scalev auth login --with-email
scalev email domains list
scalev email domains add mail.example.org --name Bookings
scalev email domains verify ID
scalev email send --to delivered@scalev.test --subject Hello --text Welcome --idempotency-key welcome-42
scalev email logs
scalev email webhooks listen --forward-to http://localhost:3000/email
```

To follow a single app from its linked folder, use the app ID in both commands.

```sh
APP_ID=$(scalev apps get --json | jq -r '.app.id')
scalev email logs --app "$APP_ID"
scalev email webhooks listen --app "$APP_ID" --forward-to http://localhost:3000/email
```

Use the `app_id` query parameter on `GET /v3/emails` and `GET /v3/email-events` for the same filter. Read `app_id` on a message and `data.app_id` on an event. The value is `null` for business email sent directly through the API. Existing clients can keep using `project_id`. When sending both names, supply the same ID.

The listener polls `GET /v3/email-events` and forwards unsigned event JSON to a local HTTP endpoint. Use `--after-id` to resume. For MCP, search for `sendEmail` or `sendEmailBatch` and supply a top-level `idempotency_key` alongside `body`. Send real messages only with the user's explicit authorization.

## Delivery events

Subscribe to `email.sent`, `email.delivered`, `email.delivery_delayed`, `email.bounced`, `email.complained`, `email.opened`, `email.failed` and `email.suppressed`. A hard bounce or complaint suppresses future deliveries to that address for your business. A delayed delivery can still succeed.

## Try a cookbook

[Sell software for a one-time payment](/docs/sell-one-time-software-with-scalev) and send a welcome message after verifying payment.
