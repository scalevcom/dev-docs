---
title: "Sell skills over MCP"
excerpt: "Let buyers sign in through your app and approve an AI client without a Scalev account. Keep private calculations on your server."
deprecated: false
hidden: false
metadata:
  robots: index
---

## What you will build

Turn the [public Stockroom calculator](/docs/host-an-mcp-server) into a service for paying buyers. A buyer connects their AI client to your app, signs in with your own account system and approves read access. They can use the service without a Scalev account.

## Before you start

Start with the working calculator and a test buyer. You need a buyer login, an OAuth authorization server compatible with your client, and a trusted record of who can use each product. You can operate your own issuer or use an identity provider. The AI client registers with your issuer. Scalev’s [merchant OAuth](/docs/authorization-with-o-auth) is a separate flow for accessing a merchant’s business data. This example adds access checks to your existing systems. You supply the issuer, purchase records and login screens.

For a one-time purchase, [verify payment before granting access](/docs/sell-one-time-software-with-scalev). For recurring access, [track each paid period](/docs/sell-subscription-software-with-scalev). Start with fictional purchases. A checkout redirect alone never grants access.

## How it works

1. Your app verifies the buyer’s purchase and records access to `restock`.
2. Their client discovers your issuer and opens your sign-in and consent page.
3. You show the client, requested actions and eligible products. Record the approved subset on a separate grant for this buyer and client. Support denial.
4. The client sends a token for your MCP resource. Your Worker checks both that grant and current ownership before serving a request.

Keep the seller's deployment login, the buyer's token and any business API credential separate. Never forward the client's token to another service. A buyer can keep any text already read, so keep proprietary calculations on the server.

## 1. Connect your authorization server

Before you connect private data, require authorization on every protected MCP request. Check that the buyer can still use the requested service. Hiding a tool from a list leaves direct calls possible unless the handler checks access too.

With [MCP OAuth](https://modelcontextprotocol.io/specification/latest/basic/authorization), a buyer adds your server URL, signs in with your app and approves access for the AI client. Your app can use its own authorization server or a compatible identity provider. The client receives a token for your MCP endpoint. Keep your CLI session and business credentials out of the buyer’s client.

- Return HTTP 401 with a Bearer challenge that points to the public protected resource metadata. Advertise your MCP URL and authorization server. Use the real HTTPS origin for each deployment.
- Match the client’s registration method and redirect URI. The protected Stockroom demo used dynamic registration and a desktop loopback callback. Hosted clients can require a registered HTTPS callback. Check each client you plan to support.
- Use authorization code with PKCE S256, a clear consent screen, short-lived tokens and revocation. Check the token’s issuer, intended resource, validity and permissions. Keep grant state on the server. For a small app you can use [SQLite in an App Durable Object](/docs/apps-database).

Use separate resource URLs, client registrations and grant storage for each environment. For external clients, use a public HTTPS host without a private Preview gate. Return the issuer’s metadata and your protected resource metadata without authentication. For example, serve the following document at `/.well-known/oauth-protected-resource/mcp`. Replace both hostnames with your public HTTPS endpoints. [RFC 9728](https://www.rfc-editor.org/rfc/rfc9728.html) describes the discovery format.

```json
{
  "resource": "https://stockroom.example/mcp",
  "authorization_servers": ["https://login.example"],
  "scopes_supported": ["restock:read"]
}
```

Use your issuer's supported library for the code exchange and token validation. Bind every short-lived, single-use code to the client, exact redirect, resource, buyer, scope and PKCE challenge. Protect sign-in and consent against CSRF and framing. Rate-limit login and registration. The [buyer access guide](https://github.com/scalevcom/skills/blob/main/skills/scalev-apps-mcp/references/buyer-access.md) covers client registration and callback checks.

## 2. Protect a single-product server

Save `access.mjs` alongside your Worker. In this example, every tool, resource and skill belongs to **one** product. The same check covers listings and direct calls, including compatibility tools.

```js
export async function checkAccess(request, access) {
  const grant = await access.verify(request.headers.get("Authorization"))
  if (!grant) {
    const metadata = new URL("/.well-known/oauth-protected-resource/mcp", access.resource)
    return new Response(null, {
      status: 401,
      headers: {
        "WWW-Authenticate": `Bearer resource_metadata="${metadata}", scope="restock:read"`,
        "Cache-Control": "no-store"
      }
    })
  }
  if (!grant.scopes.includes("restock:read") ||
      !grant.approvedProducts.includes("restock") ||
      !await access.owns(grant.buyerId, "restock")) {
    return new Response(null, { status: 403 })
  }
  return null
}
```

Import `{ checkAccess }` from `"./access.mjs"`. Make the Worker's `fetch` handler asynchronous. After checking the route and Origin, replace the direct `return mcp.fetch(request)` with the following code. Serve the public metadata route before the `/mcp` path check.

```js
const denial = await checkAccess(request, access)
if (denial) return denial
return mcp.fetch(request)
```

Implement `access` on the server with three values.

- `resource` is the configured canonical MCP URL for this deployment. Never derive it from an untrusted host header.
- `verify(header)` validates the bearer token for your issuer and resource, checks expiration and looks up the active grant bound to this token, buyer and client. Return `null` for missing, invalid, expired or revoked credentials. Return `{ buyerId, scopes, approvedProducts }` for an active grant. Use the verified buyer ID and arrays of authorized scopes and approved product IDs.
- `owns(buyerId, productId)` reads current access from your trusted purchase records. Deny the request if verification fails. Never trust a buyer or product ID supplied by the model.

## Test locally

Save `check-access.mjs` and run `node check-access.mjs`. These checks exercise the access decision with fake grants. Test the real issuer separately.

```js
import assert from "node:assert/strict"
import { checkAccess } from "./access.mjs"

const grant = { buyerId: "demo", scopes: ["restock:read"], approvedProducts: ["restock"] }
const grants = new Map([
  ["Bearer first", grant],
  ["Bearer second", grant],
  ["Bearer unrelated", { ...grant, approvedProducts: ["audit"] }],
  ["Bearer limited", { ...grant, scopes: [] }]
])
let owned = true
const access = {
  resource: "https://stockroom.example/mcp",
  verify: async header => grants.get(header),
  owns: async (buyer, product) => owned && buyer === "demo" && product === "restock"
}
async function check(token) {
  const headers = token ? { Authorization: "Bearer " + token } : {}
  return checkAccess(new Request(access.resource, { headers }), access)
}
const challenge = await check()
assert.equal(challenge.status, 401)
assert.ok(challenge.headers.get("WWW-Authenticate").includes("/.well-known/oauth-protected-resource/mcp"))
assert.equal((await check("unrelated")).status, 403)
assert.equal((await check("limited")).status, 403)
assert.equal(await check("first"), null)
grants.delete("Bearer first")
assert.equal((await check("first")).status, 401)
assert.equal(await check("second"), null)
owned = false
assert.equal((await check("second")).status, 403)
```

## Deploy and verify

Deploy the protected build to [private Preview](/docs/deploy-a-hosted-app#deploy-to-preview). Test the login page, metadata and denial cases. Keep a separate test issuer and use fictional buyers.

| Symptom | What to check |
| --- | --- |
| A 401 includes `X-Scalev-Preview: locked` | The Preview gate answered before your Worker. Use the CLI for Preview testing. Never give buyers a Preview token. |
| The consent URL displays the homepage | A static `index.html` can catch browser navigations. Serve the homepage and consent page from the Worker and keep only CSS and JavaScript in the static build. |
| A valid form POST returns 403 only in Preview | Check the browser’s Origin and the CSRF cookie. Preview can override the referrer policy. A `<meta name="referrer" content="same-origin">` tag on the consent page lets the browser send a verifiable Origin for same-origin form submissions. Keep the Origin and CSRF checks. |

After you complete the [release checks](#before-you-publish) with a test buyer, publish the tested deployment with `scalev apps publish --deployment DEPLOYMENT_ID`. Use the returned Production URL with `/mcp` appended. Production has no Preview gate.

For a private service, test with a fresh buyer session and no seller credentials. Confirm anonymous access fails, deny one consent request, then approve a new one. Ask the AI client to read a supporting file and run a tool. Inspect the calls and compare the answer with a known result. Revoke the grant and confirm that the next request fails.

For a desktop client that supports dynamic registration, [try the Stockroom login flow](https://github.com/scalevcom/skills/blob/main/skills/scalev-apps-mcp/references/buyer-access.md#acceptance-checks). With the single-lot demo, ask for 14 days and expect 6 cases or 36 bags. Check the client’s actual calls. Test invalid redirect URIs, reused codes and an expired grant as well.

## Before you publish

Verify that every protected path rejects anonymous and unauthorized requests. Confirm that static URLs cannot expose private files. Apply durable rate limits and redact credentials and customer data from logs. Give buyers a way to disconnect, invalidate active credentials on revocation and explain how to reconnect after expiry.

## Advanced implementation for sellers

The guard above assumes the entire catalog belongs to one product. Before adding a second product, filter each listing and authorize each direct call or file read against the specific product. Use these patterns when you sell multiple products, deliver a private method in stages or want to check purchases from your Scalev store. The [public calculator](/docs/host-an-mcp-server) has no account or billing integration.

### Limit each connection to approved products

Check both what the buyer owns **now** and what they approved for this client. Save stable product IDs and permissions with the buyer, client and grant. A refresh must never add new products to the grant.

For example, a buyer approves a stock audit and a restock planner. You later add a forecasting product to the bundle. Keep the same connection and database during the upgrade test.

| Test | Expected result |
| --- | --- |
| Call forecasting using the original token, then a refreshed token if supported | Both fail even if the buyer now owns forecasting |
| Approve forecasting on a second connection | Only that connection can run it |
| Revoke the first connection | The second still works |
| Remove the buyer’s forecasting access | The second connection also loses forecasting on its next request |

### Deliver private topics or steps

Give each method a stable ID, content version and list of permitted files and operations. Serve an independent topic on demand. For a guided process, keep the current step and confirmed choices on the server. Bind progress to the buyer, connection and method version so a client cannot skip a required confirmation. Resume the same version or ask the buyer to restart. Put calculations in typed tools and check boundaries such as partial cases and zero capacity.

### Give buyers control

Show **Owned products** separately from **Connected apps**. For each client, display the approved products, the last use if available, and an action to revoke that connection. Invalidate its access and refresh credentials together. Explain whether a missing skill needs a purchase, renewed access or new consent.

### Check a Scalev purchase

You can use your own buyer accounts. If you already sell through a Scalev storefront, you can also verify the shopper’s identity and digital access before issuing your own MCP grant.

1. Follow [Storefront auth](/docs/storefront-api-auth). Use the publishable key for public store routes. From the Worker, verify the customer token with [GET /v3/stores/{store_id}/customers/me](/reference/getcustomerme). Use the configured store’s `unique_id` in the path and verify the returned store.
2. Map each product to a digital variant on the server. Use a [restricted business credential](/docs/use-the-scalev-api-in-apps) with `product:read` to [list customers for that variant](/reference/listvariantcustomers). Match both numeric IDs, `customer.id` and `store.id`, from the verified profile. Search can return partial matches. Follow the result cursors and deny access if you cannot verify a match. Keep customer lists and credentials on the server.
3. For [recurring access](/docs/sell-subscription-software-with-scalev), check the paid period and item status separately. Verify [webhook signatures](/docs/verifying-a-webhook-request) before processing and deduplicate by `event_unique_id`. A new unpaid subscription grants nothing. Honor the paid period for a scheduled cancellation and remove a revoked item promptly.

The Stockroom demo used invited buyers and fictional inventory. It did not process payments or verify live purchases. Use simulated customers for development. The managed business API key can reach live store data from Preview. Test a different store, missing ownership, duplicate events and expired access before inviting buyers.
