---
title: "Use the Scalev API in Apps"
excerpt: "Choose a credential for your own business, another merchant or a shopper. Your app controls who can see the data it requests."
deprecated: false
hidden: false
metadata:
  robots: index
---

Choose the credential based on whose business the app serves.

| Use case | Credential | Where requests run |
| --- | --- | --- |
| Your own business, such as an internal order dashboard | Restricted business API key | App server |
| Other Scalev merchants connecting their own businesses | OAuth App and a grant covering the selected business | App server |
| A public catalog or shopper checkout | Storefront API and a store publishable key | Browser, directly through the [Storefront API](/docs/storefront-api-overview) |

Your app decides which visitors can see each business's data. Preview access lets someone open the site. Check their session, business and permissions in your own server code before you call the API.

## Connect your own business

1. Open your app in **Apps** and go to **Secrets**. Choose **Hubungkan Scalev API** (Connect Scalev API).
2. Check the business name, select the permissions you need and confirm. To read recent orders, select only `order:list`. You need permission to create API keys and write secrets in both environments. You can grant permissions you currently hold.
3. Use `BUSINESS_API_KEY` in server code. Preview and Production share one restricted key and access **the same live business data**. Start with reads. A write in Preview can affect customers.
4. In a standard Worker, pass `env.BUSINESS_API_KEY`. Inside the default `App` Durable Object, use `this.env.BUSINESS_API_KEY`. Use a test double locally and in the private editor draft. Check the real binding in hosted Preview.

From a Worker, pass the key only to the intended Scalev API endpoint. For example, after checking permission to read orders, request five rows with [List orders](/reference/listorders).

```js
const response = await fetch("https://api.scalev.com/v3/orders?page_size=5", {
  headers: { Authorization: "Bearer " + env.BUSINESS_API_KEY },
  redirect: "error",
  signal: AbortSignal.timeout(10000)
})
```

Check for a missing key before calling and handle errors before reading the body. Return only the fields the viewer needs. Keep credentials, callbacks and customer data out of logs, prompts and browser bundles.

Use **Secrets → Scalev API** to edit permissions, rotate both copies or disconnect. One managed key belongs to each connected app, separate from the ten ordinary business keys. A key keeps its approved scopes through staffing changes. Revoke unused keys explicitly. Trash suspends the connection. Restore reactivates a valid key. Permanent deletion removes it.

## Connect other merchants with OAuth

Register an **OAuth App** in **Developers**. Configure the exact HTTPS callback URL for each environment, using a separate registration where appropriate. For the same order list, request only `order:list`. Store the client ID and secret on the server. For example, use the CLI's hidden prompts to enter credentials for each environment.

```sh
scalev apps secrets set OAUTH_CLIENT_ID --separate
scalev apps secrets set OAUTH_CLIENT_SECRET --separate
scalev apps secrets list
```

Follow [Authorization with OAuth](/docs/authorization-with-o-auth) for the authorization code flow with PKCE. Tie each attempt to the signed-in merchant. Store each grant securely on the server, serialize refreshes for each grant and revoke it on disconnect.

Use `GET /v3/me` to check the businesses connected to the grant. Allow only a business that both your app and the grant authorize. Send the selected `unique_id` as `b_uid`. Recheck the selection before each request.

To receive events for connected merchants, configure [OAuth app webhooks](/docs/apps-webhooks).

## Verify and troubleshoot

- Run `scalev apps deploy` and `scalev apps preview open`. Sign in to the app and compare a read-only result with the selected business. Check that signed-out requests and other tenants receive an access error before any business request.
- **401 from Scalev** means you should check the managed connection or refresh the OAuth grant. A Preview challenge with `X-Scalev-Preview: locked` asks you to open Preview first.
- **403** means you should check permissions and the selected business. OAuth requires both the granted scopes and the authorizing member's current role. For a restricted key, check the key's own scopes.
- **429** means you should respect `Retry-After` and back off. Keep retries bounded and check the result of a write before repeating it.
- **Binding conflict** means a manual secret or another binding already uses `BUSINESS_API_KEY`. Move the existing integration to a separate name first. For an interrupted connection, use **Coba lagi** to finish the same operation.

## Try a cookbook

[Build a private order dashboard](/docs/order-dashboard) with a restricted key, then add merchant OAuth. For a public shop, [build a browser storefront](/docs/build-a-browser-only-storefront).
