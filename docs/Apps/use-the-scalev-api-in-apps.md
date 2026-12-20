---
title: "Use the Scalev API in Apps"
excerpt: "Build a private order dashboard with a restricted key or let merchants connect their businesses with OAuth."
deprecated: false
hidden: false
metadata:
  robots: index
---

Choose the credential based on whose business the app serves.

| Use case | Credential | Where requests run |
| --- | --- | --- |
| Your own business, such as an internal order dashboard | Restricted business API key | App server |
| Other Scalev merchants connecting their own businesses | OAuth App and a grant for each connected business | App server |
| A public catalog or shopper checkout | Storefront API and a store publishable key | Browser or app server |

The examples below read five orders with `order:list`. Check the [list orders reference](/reference/listorders) for the fields and filters your app needs. A signed-in visitor also needs permission to view the selected business's orders in **your app**. Preview access controls who can open the site. Your app controls who can view business data.

## Connect your own business

1. Open your app in **Apps** and go to **Secrets**. Choose **Hubungkan Scalev API** (Connect Scalev API).
2. Check the business name, select only `order:list`, and confirm. You need permission to create API keys and write secrets in both environments. You can grant permissions you currently hold.
3. Use `BUSINESS_API_KEY` in server code. Preview and Production share one restricted key and access **the same live business data**. Start with reads. A write in Preview can affect customers.
4. In a standard Worker, pass `env.BUSINESS_API_KEY`. Inside the default `App` Durable Object, use `this.env.BUSINESS_API_KEY`. Use a test double locally and in the private editor draft. Check the real binding in hosted Preview.

The following helper accepts a trusted viewer from your server's session and authorization checks. Derive `canReadOrders` from your app's access rules. Treat missing sessions and unauthorized users as denied. Keep the request destination fixed and return only the fields the page needs.

```js
async function orders(viewer, token, business) {
  if (!viewer?.canReadOrders) return new Response("Access denied", { status: 403 })
  if (!token) return new Response("Connect Scalev API", { status: 503 })
  const url = new URL("https://api.scalev.com/v3/orders")
  url.searchParams.set("page_size", "5")
  if (business) url.searchParams.set("b_uid", business)
  const result = await fetch(url, {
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

In your `App.fetch(request)` route, use your own session lookup.

```js
if (request.method === "GET" && new URL(request.url).pathname === "/api/orders") {
  const viewer = await this.authorizeSession(request)
  return orders(viewer, this.env.BUSINESS_API_KEY)
}
```

Implement `authorizeSession` with your app's authentication system. Keep credentials in server bindings and keep request headers, tokens, order bodies and callback URLs out of logs, AI prompts, source files and browser bundles. Anyone with permission to deploy server code can use the bindings.

Use **Secrets → Scalev API** to edit permissions, rotate both copies or disconnect. One managed key belongs to each connected app, separate from the ten ordinary business keys. A key keeps its approved scopes through staffing changes. Revoke unused keys explicitly. Trash suspends the connection. Restore reactivates a valid key. Permanent deletion removes it.

## Connect other merchants with OAuth

Register an **OAuth App** in **Developers**. Configure the exact HTTPS callback URL for each environment, using a separate registration where appropriate. Request only `order:list`. Store the client ID and secret on the server. For example, use the CLI's hidden prompts to enter credentials for each environment.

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
async function merchantOrders(env, viewer, session) {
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

## Verify and troubleshoot

- Run `scalev apps deploy` and `scalev apps preview open`. Sign into the app and compare the five rows with the selected business. Check that signed-out requests and other tenants receive an access error before any order request.
- **401 from Scalev** means you should check the managed connection or refresh the OAuth grant. A Preview challenge with `X-Scalev-Preview: locked` asks you to open Preview first.
- **403** means you should check permissions and the selected business. OAuth requires both the granted scopes and the authorizing member's current role. For a restricted key, check the key's own scopes.
- **429** means you should respect `Retry-After` and back off. Keep retries bounded and check the result of a write before repeating it.
- **Binding conflict** means a manual secret or another binding already uses `BUSINESS_API_KEY`. Move the existing integration to a separate name first. For an interrupted connection, use **Coba lagi** to finish the same operation.

See [OAuth authorization](/docs/authorization-with-o-auth), [app secrets](/docs/hosted-app-secrets) and [storefront setup](/docs/build-a-browser-only-storefront).
