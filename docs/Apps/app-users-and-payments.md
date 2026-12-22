---
title: "App users and payments"
excerpt: "Use server variables, sign buyers in and sell access through Scalev checkout."
deprecated: false
hidden: false
metadata:
  robots: index
---

Add a Worker to your app and deploy a new Preview build. Older builds need a rebuild to pick up the new server bindings. Publish the tested build separately. Run these examples on a hosted app origin. Local development does not connect to the hosted buyer services.

## Configure your server

In your app settings, add readable variables for values such as a store ID, a variant ID or a feature flag. The store and variant pickers use your business permissions. They save the selected unique ID as a string. You can also paste the ID or use it directly in server code. Selecting a resource does not grant access to it.

Use the same value in both environments by default. To separate them, set both values or update one environment on an existing variable. A shared write replaces both values. Anyone with Apps Secrets Read can read both values. Keep credentials in [write-only secrets](/docs/hosted-app-secrets). Both are available to server code, so review who can change or deploy that code.

```sh
scalev auth login --with-secrets
scalev apps env set STORE_ID "$STORE_UID" --kind store
scalev apps env set PLAN_ID "$VARIANT_UID" --kind variant
scalev apps env set BANNER "Welcome"
scalev apps env set BANNER "Testing" --env preview
scalev apps env list
scalev apps env delete BANNER --yes
```

Use `--app ID` outside a linked project. Names start with an uppercase letter and can contain uppercase letters, digits and underscores. Use up to 64 characters and 1 to 5,120 bytes per value. Runtime binding names, the `SCALEV_` prefix and existing secret names are reserved. Read strings as `env.STORE_ID` or `env.BANNER` inside the handler.

The API and Scalev MCP use the same operations and permissions. List variables with `GET /v3/hosted-apps/{id}/variables`. Send `PUT` to `/v3/hosted-apps/{id}/variables/{name}` with `{"shared":"Welcome","kind":"text"}` or `{"preview":"Testing","production":"Welcome"}`. The optional kind is `text`, `store` or `variant`. Append `/preview` or `/production` and supply only that value to edit one environment. Use the revision from the list when editing to detect another writer. Delete the whole variable with `DELETE` on its named path. Creating, sharing and deleting require both write scopes.

## Sign in a buyer

Use your own authentication or enable sign-in with the hosted browser helper. Accounts belong to this app and environment. Buyers never need a Scalev merchant login. Use a stable app user ID for app data. Payment access follows the buyer's current verified email and the current customer email in the business.

Import the helper from a browser module on the app origin. Give the challenge its own container, then connect these functions to the form's submit events. Run the sign-in action directly from a user gesture so a verification window can open on custom domains.

```js
import { createAuth } from '/.scalev/auth/client.js'

const auth = await createAuth(document.querySelector('#challenge'))
let challenge

async function send(email) {
  const result = await auth.sendEmailCode(email)
  challenge = result.challenge
}

async function verify(code) {
  await auth.verifyEmailCode(challenge, code)
  location.assign('/account')
}
```

The code expires after five minutes. After five failed attempts, request another code. In Preview, open your app's private email inbox. In Production, codes use a separate sending limit and the existing transactional email price. Use `auth.changeEmail(newEmail)` and verify the returned challenge to change the app email. This leaves the business's customer records unchanged.

- Call `await auth.getUser()` to read the current user and `await auth.signOut()` to end the session.
- To offer Google sign-in, register the app origin in your own Google web client and set `GOOGLE_CLIENT_ID`. Set a separate Preview ID to enable Google there. A shared value enables Google in Production only. When `auth.googleEnabled` is true, call `await auth.signInWithGoogle(buttonContainer)` from a user gesture. If the result includes a `challenge`, complete the email code step with that challenge.
- After a recent sign-in, use `auth.registerPasskey()`. Call `auth.signInWithPasskey()` on the same hostname. Use `auth.listPasskeys()` and `auth.revokePasskey(id)` to manage keys. Keep the email option available when buyers change domains or devices.
- Scalev supplies Turnstile by default. On custom domains, the verification window returns to the app. Allow popups for this action. To use your own reCAPTCHA v3 for an environment, configure your site key and secret in the dashboard and complete the verification check. You can switch back to the managed option.

## Read access on the server

```js
async function account(request, env) {
  const user = await env.AUTH.getUser(request)
  if (!user) return new Response('Sign in first', { status: 401 })
  const access = await env.PAYMENTS.access({
    storeId: env.STORE_ID,
    email: user.email
  })
  return Response.json({ active: access.hasVariant(env.PLAN_ID) }, {
    headers: { 'Cache-Control': 'private, no-store' }
  })
}
```

With your own authentication, replace `env.AUTH.getUser(request)` with your server's session lookup. Require a verified email. Never let the browser choose the email for access or subscription management. The app authenticates the buyer and Scalev checks the store, customer and ownership of each requested subscription or item. A purchase from an existing Scalev checkout page can unlock the app when the buyer later verifies that same email. No claim step is required.

Use `env.PAYMENTS.checkout` to sell [one-time access](/docs/sell-one-time-software-with-scalev) or [a subscription](/docs/sell-subscription-software-with-scalev). Each checkout takes one explicit variant. Scalev determines its price and billing interval. Use the returned PayLink when available. Check access again after the buyer returns. Opening a return URL never proves payment.

## Test in Preview

Open the simulated payment link and choose an outcome. A successful initial payment grants Preview access. Unpaid outcomes leave access unchanged. Preview keeps its own users and test purchases. It cannot create live orders, charge buyers or manage live subscriptions. Test renewals and plan changes separately with an authorized Production purchase.
