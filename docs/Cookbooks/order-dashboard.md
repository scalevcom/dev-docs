---
title: "Build a private order dashboard"
excerpt: "Show five recent orders to an authorized teammate. Extend the dashboard to let other merchants connect their own businesses."
deprecated: false
hidden: false
metadata:
  robots: index
---

## What you will build

Give a teammate a dashboard with the IDs and statuses of your five most recent orders. Start with one business. If you offer the app to other merchants, add the OAuth extension below.

## Before you start

Use an app with a [server handler](/docs/apps-runtime), a signed-in viewer and a server-side permission check. The local test uses fictional data and needs only Node.js 22 or later. For hosted testing, [connect your business](/docs/use-the-scalev-api-in-apps#connect-your-own-business) with only `order:list`.

## How it works

The browser calls `GET /api/orders` on your app. Your server checks the session and permissions, reads [List orders](/reference/listorders) with a server credential and returns just two fields per row. The browser never receives a business key or an OAuth token.

## 1. Read five orders on the server

Save this module as `src/orders.mjs`. The optional `send` parameter lets a local test substitute a fake API.

```js
export async function orders(viewer, token, business, send = fetch) {
  if (!viewer?.canReadOrders) return new Response("Access denied", { status: 403 })
  if (!token) return new Response("Connect Scalev API", { status: 503 })
  const url = new URL("https://api.scalev.com/v3/orders")
  url.searchParams.set("page_size", "5")
  if (business) url.searchParams.set("b_uid", business)
  const result = await send(url, {
    headers: { Authorization: "Bearer " + token },
    redirect: "error", signal: AbortSignal.timeout(10000)
  })
  if (!result.ok) return new Response("Order service unavailable", { status: 502 })
  const { data } = await result.json()
  return Response.json(data.map(({ id, status }) => ({ id, status })), {
    headers: { "Cache-Control": "private, no-store" }
  })
}
```

## 2. Connect the route and display the result

Add `import { orders } from "./orders.mjs"` at the top of `src/worker.js`. In `App.fetch(request)`, add the following route. Replace `this.authorizeSession` with your own session lookup. It must return a trusted viewer for this business with `canReadOrders` set by the server, or `null` for a signed-out request.

```js
if (request.method === "GET" && new URL(request.url).pathname === "/api/orders") {
  const viewer = await this.authorizeSession(request)
  return orders(viewer, this.env.BUSINESS_API_KEY)
}
```

Add this table to your signed-in page. Use text nodes for values from the API.

```html
<table>
  <thead><tr><th>Order</th><th>Status</th></tr></thead>
  <tbody id="recent"></tbody>
</table>
<p id="message" role="status"></p>
<script type="module">
  const message = document.querySelector("#message")
  try {
    const response = await fetch("/api/orders")
    if (!response.ok) throw new Error()
    const rows = await response.json()
    for (const order of rows) {
      const row = document.querySelector("#recent").insertRow()
      row.insertCell().textContent = order.id
      row.insertCell().textContent = order.status
    }
    if (!rows.length) message.textContent = "No orders yet."
  } catch {
    message.textContent = "Orders unavailable. Check your access."
  }
</script>
```

## Test locally

Save `check.mjs` in the app root and run `node check.mjs`. Both rejected requests must finish before the mock sees a call. The allowed response must omit the extra field.

```js
import assert from "node:assert/strict"
import { orders } from "./src/orders.mjs"

let calls = 0
const fake = async url => {
  calls++
  assert.equal(url.searchParams.get("page_size"), "5")
  return Response.json({ data: [{ id: 1, status: "pending", privateNote: "omit" }] })
}
for (const viewer of [null, { canReadOrders: false }]) {
  assert.equal((await orders(viewer, "test", null, fake)).status, 403)
}
assert.equal(calls, 0)
const response = await orders({ canReadOrders: true }, "test", null, fake)
assert.deepEqual(await response.json(), [{ id: 1, status: "pending" }])
assert.equal(calls, 1)
```

## Optional extension for other merchants

For [merchant OAuth](/docs/authorization-with-o-auth), add the following helpers to the server module. Implement the session methods against your own storage. Keep the helpers in `src/orders.mjs`. Import `merchantOrders` into the Worker and replace the single-business call in step 2 with `merchantOrders(this.env, viewer, session)`, using the authenticated merchant session. Never fall back to your own business key when a grant fails.

Go to **Settings → Developers → OAuth Apps** and choose **Create OAuth App**. Request only `order:list` for this example. Check that the business registering the integration has a business email.

Register a callback such as `https://orders.example.com/oauth/callback`. For a callback hosted by your app, [connect a custom domain](/docs/manage-apps#choose-the-production-addresses) first. Scalev rejects the default `scalev.app` addresses, including Preview, as merchant OAuth callbacks.

Keep the credentials on the server. For a staging test, use a separate registration and a published test app with its own domain. In the linked folder, [sign in with secret access](/docs/hosted-app-secrets) and use the CLI’s hidden prompts. Use `--separate` to keep the Production credentials out of Preview. If you only run OAuth on the published domain, disable the connection in Preview and enter unused test values there.

```sh
scalev apps secrets set OAUTH_CLIENT_ID --separate
scalev apps secrets set OAUTH_CLIENT_SECRET --separate
scalev apps secrets list
```

### Start consent

Start from an authenticated, CSRF-protected action. Use a fixed registered callback from deployment configuration. Save the random state, verifier, callback and a ten-minute deadline in a server-side record bound to that session. Each sign-in attempt gets its own record.

```js
const encode = bytes => btoa(String.fromCharCode(...new Uint8Array(bytes)))
  .replaceAll("+", "-").replaceAll("/", "_").replace(/=+$/, "")
const random = () => encode(crypto.getRandomValues(new Uint8Array(32)))

async function startConsent(env, callback, session) {
  const state = random()
  const verifier = random()
  const hash = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(verifier))
  await session.saveAttempt({ state, verifier, callback, expires: Date.now() + 600000 })
  const url = new URL("https://auth.scalev.com/oauth/authorize")
  url.search = new URLSearchParams({
    client_id: env.OAUTH_CLIENT_ID, redirect_uri: callback, response_type: "code",
    scope: "order:list", state, code_challenge: encode(hash), code_challenge_method: "S256"
  }).toString()
  return Response.redirect(url, 302)
}
```

### Exchange the code and refresh access

Use the session that started consent. Implement `takeAttempt` as a single-use lookup and deletion scoped to that session and state. Verify the issuer and callback before exchanging the code. Send the browser to a clean URL after the exchange.

```js
async function exchange(env, grant) {
  const response = await fetch("https://api.scalev.com/v3/oauth/token", {
    method: "POST", headers: { "Content-Type": "application/json" },
    redirect: "error", signal: AbortSignal.timeout(10000),
    body: JSON.stringify({ ...grant, client_id: env.OAUTH_CLIENT_ID,
      client_secret: env.OAUTH_CLIENT_SECRET })
  })
  if (!response.ok) throw new Error("Reconnect Scalev")
  const pair = await response.json()
  if (!pair.access_token || !pair.refresh_token || !(pair.expires_in > 0))
    throw new Error("Incomplete token response")
  return { ...pair, expires: Date.now() + pair.expires_in * 1000 }
}

async function finishConsent(env, request, session) {
  const url = new URL(request.url)
  const params = url.searchParams
  const state = params.get("state")
  const code = params.get("code")
  const attempt = state && await session.takeAttempt(state)
  if (!attempt || attempt.state !== state || attempt.expires <= Date.now() ||
      attempt.callback !== url.origin + url.pathname || params.has("error") ||
      params.get("iss") !== "https://api.scalev.com/v3/oauth" || !code)
    throw new Error("Start consent again")
  const pair = await exchange(env, { grant_type: "authorization_code", code,
    redirect_uri: attempt.callback, code_verifier: attempt.verifier })
  await session.saveGrant(pair)
}

async function currentToken(env, session) {
  return session.withGrantLock(async () => {
    let pair = await session.loadGrant()
    if (!pair) throw new Error("Connect Scalev")
    if (pair.expires <= Date.now() + 60000) {
      pair = await exchange(env, { grant_type: "refresh_token",
        refresh_token: pair.refresh_token })
      await session.saveGrant(pair)
    }
    return pair.access_token
  })
}
```

The session methods are app-owned adapters. Use private, encrypted server storage keyed by tenant and grant. Keep the encryption key in a separate server secret. Serialize refreshes for the same grant across sessions and atomically replace both tokens. A grant may cover several businesses. Revoke it through the OAuth revocation endpoint on disconnect and clear the local grant. Handle denied consent or an expired refresh token by offering **Connect Scalev** again.

### Select the business

Call `GET /v3/me` after consent and refresh. Offer the active `connected_businesses` by name. Select a sole connection automatically. With multiple connections, store the merchant's choice in their server session after checking it against the grant and their app account. Recheck it on every read. Keep data and caches separate by tenant and business.

```js
export async function merchantOrders(env, viewer, session) {
  if (!viewer?.canReadOrders) return new Response("Access denied", { status: 403 })
  const token = await currentToken(env, session)
  const me = await fetch("https://api.scalev.com/v3/me", {
    headers: { Authorization: "Bearer " + token }, redirect: "error", signal: AbortSignal.timeout(10000)
  })
  if (!me.ok) return new Response("Reconnect Scalev", { status: 403 })
  const { connected_businesses } = await me.json()
  const id = session.selectedBusiness
  if (!id || !viewer.businessIds?.includes(id) ||
      !connected_businesses.some(b => b.unique_id === id && b.is_enabled && b.scopes.includes("order:list")))
    return new Response("Choose an authorized business", { status: 403 })
  return orders(viewer, token, id)
}
```

Supply the selected `unique_id` as `b_uid` on business requests. A revoked selection requires a fresh choice. This protects merchants from accidentally seeing another connected business's orders.

## Deploy and verify

[Deploy to private Preview](/docs/deploy-a-hosted-app#deploy-to-preview). The managed key can read live orders. Compare the rows with the selected business. Sign out inside the app while retaining Preview access and check that `/api/orders` returns 403. For the OAuth extension, use your published test app on its registered callback domain. Try a second merchant, revoke one grant and check that only the intended account loses access.

## Before you publish

Test a missing binding, expired grant, denied scope and rate limit. Follow [API troubleshooting](/docs/use-the-scalev-api-in-apps#verify-and-troubleshoot). Keep each tenant’s data and cache separate. Never log the request headers, order bodies or callback URLs. Publish only after both allowed and denied reads behave as expected.
