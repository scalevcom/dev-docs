---
title: "Host an MCP server on Scalev Apps"
excerpt: "Give an AI client tools to call, deliver a skill with supporting files, and let buyers connect with an account in your app."
deprecated: false
hidden: false
metadata:
  robots: index
---

A coffee seller wants an assistant to answer “How many cases should I buy for the next 14 days?” The seller can host a Model Context Protocol (MCP) server at `https://your-app.example/mcp`. The assistant connects to that address, reads the purchasing rules and calls a calculator.

You use the Scalev CLI to deploy the app. Your buyers can sign in with your own account system without a Scalev account. The [Scalev MCP connector](/docs/scalev-mcp-connector) is for assistants working with a Scalev business. Give buyers the URL of **your app**.

## Choose what to share

| What you offer | What the assistant receives |
| --- | --- |
| A calculator or lookup | A tool with typed inputs and a result |
| A method the buyer can keep | A skill with a `SKILL.md` guide and any supporting files |
| Access to a private service | An authorized tool that runs the method on your server and returns the result |

Buyers can keep instructions they have already read. Revoking access stops future requests. If you sell ongoing access to a proprietary calculation, keep the calculation in your Worker.

## Install the coding skill

From your app folder, install the [official skill](https://github.com/scalevcom/skills/tree/main/skills/scalev-apps-mcp) with the [Scalev CLI](/docs/scalev-cli).

```sh
scalev skill install scalev-apps-mcp
```

This gives your coding agent instructions for building the server. Buyers only need an MCP client. For example, ask your coding agent to do the following.

> Build a read-only MCP server for my Scalev App. Start with fictional coffee inventory and a restock calculator. Add a skill explaining how to use it. Check both a client that reads skills and one that calls tools. Test locally before deploying.

## Run a public tool locally

Use Node.js 22 or newer and an empty folder for this example. The tool uses fixed sample data and allows anonymous requests. Keep customer records and private methods out of this version.

```sh
npm init -y
npm install @modelcontextprotocol/server@2.5.0 zod@4
```

Create `scalev.json`. For an existing app, keep the existing app ID, build and routes. Add the handler to your Worker.

```json
{
  "version": 1,
  "handler": "worker",
  "worker": "worker.js",
  "compatibilityDate": "2026-05-18"
}
```

Create `worker.js`. The shop sells three bags a day, has 12 bags left and keeps two extra days of stock. A case holds six bags.

```js
import { createMcpHandler, McpServer } from "@modelcontextprotocol/server"
import { z } from "zod/v4"

function createServer() {
  const server = new McpServer({ name: "coffee-demo", version: "1.0.0" })
  server.registerTool("calculate_restock", {
    description: "Recommend cases to buy for the sample coffee lot",
    inputSchema: z.strictObject({ days: z.number().int().min(1).max(90) }),
    annotations: { readOnlyHint: true, openWorldHint: false }
  }, async ({ days }) => {
    const shortage = Math.max(0, (days + 2) * 3 - 12)
    const cases = Math.ceil(shortage / 6)
    const result = { cases, bags: cases * 6 }
    return {
      structuredContent: result,
      content: [{ type: "text", text: JSON.stringify(result) }]
    }
  })
  return server
}

const mcp = createMcpHandler(createServer, { maxRequestBodySize: 65536 })
export default {
  fetch(request) {
    const url = new URL(request.url)
    if (url.pathname !== "/mcp") return new Response("Not found", { status: 404 })
    const origin = request.headers.get("Origin")
    if (origin !== null && origin !== url.origin) return new Response("Forbidden", { status: 403 })
    return mcp.fetch(request)
  }
}
```

Start the app with `scalev apps dev`. Add `/mcp` to the URL the CLI prints, usually `http://127.0.0.1:8792/mcp`. In a desktop MCP client on the same computer, add a **Streamable HTTP** server with that address. This example accepts native clients and same-origin browser requests. A cloud-only client cannot reach your loopback address.

Ask the assistant to call `calculate_restock` for 14 days. Check the tool call and the answer. The shop needs 48 bags including the buffer. After subtracting the 12 bags in stock, the result is **6 cases or 36 bags**. A request for zero days should fail.

## Deliver a skill over MCP

The [runnable Stockroom example](https://github.com/scalevcom/skills/blob/main/skills/scalev-apps-mcp/references/stockroom.md) adds one workflow and a purchasing policy to the calculator. It also includes an SDK check. If you installed the coding skill, open `.agents/skills/scalev-apps-mcp/references/stockroom.md` locally.

1. Put your instructions in `skills/restock-planning/SKILL.md`. Give the skill a matching name and describe when the assistant should use it. Put the purchasing rules in `references/purchasing.md` inside that skill.
2. Validate and package only the files you intend to serve. Keep them outside the public asset directory. Resolve requests against an exact list of allowed files.
3. For clients that support the [MCP Skills extension](https://skills.extensions.modelcontextprotocol.io/specification/beta/skills), implement `skills/list` and `skills/get`. The client reads files with `resources/read`.
4. For clients that only call tools, offer `list_skills`, `get_skill` and `get_skill_resource` over the same content. These are tool names you define. Apply the same permissions on both paths.

An assistant reads the method and chooses which tools to call. Your server enforces input limits, permissions and any business rules, even if the assistant skips the instructions.

## Protect a paid service

Before you connect private data, require authorization on every protected MCP request. Check that the buyer can still use the requested service. Hiding a tool from a list leaves direct calls possible unless the handler checks access too.

With [MCP OAuth](https://modelcontextprotocol.io/specification/latest/basic/authorization), a buyer adds your server URL, signs in with your app and approves access for the AI client. Your app can use its own authorization server or a compatible identity provider. The client receives a token for your MCP endpoint. Keep your CLI session and business credentials out of the buyer’s client.

- Return HTTP 401 with a Bearer challenge that points to the public protected resource metadata. Advertise your MCP URL and authorization server. Use the real HTTPS origin for each deployment.
- Match the client’s registration method and redirect URI. The protected Stockroom demo used dynamic registration and a desktop loopback callback. Hosted clients can require a registered HTTPS callback. Check each client you plan to support.
- Use authorization code with PKCE S256, a clear consent screen, short-lived tokens and revocation. Check the token’s issuer, intended resource, validity and permissions. Keep grant state on the server. For a small app you can use [SQLite in an App Durable Object](/docs/build-a-crud-app).

## Test Preview and Production

[Link and deploy your app](/docs/deploy-a-hosted-app) with `scalev apps deploy --json` from the linked folder. Open private Preview with `scalev apps preview open`. Test the login page in a browser as well as the protocol in an MCP client.

| Symptom | What to check |
| --- | --- |
| A 401 includes `X-Scalev-Preview: locked` | The Preview gate answered before your Worker. Use the CLI for Preview testing. Never give buyers a Preview token. |
| The consent URL displays the homepage | A static `index.html` can catch browser navigations. Serve the homepage and consent page from the Worker and keep only CSS and JavaScript in the static build. |
| A valid form POST returns 403 only in Preview | Check the browser’s Origin and the CSRF cookie. Preview can override the referrer policy. A `<meta name="referrer" content="same-origin">` tag on the consent page lets the browser send a verifiable Origin for same-origin form submissions. Keep the Origin and CSRF checks. |

When you are ready to release, publish the tested deployment with `scalev apps publish --deployment DEPLOYMENT_ID`. Use the returned Production URL with `/mcp` appended. Production has no Preview gate.

For a private service, test with a fresh buyer session and no seller credentials. Confirm anonymous access fails, deny one consent request, then approve a new one. Ask the AI client to read a supporting file and run a tool. Inspect the calls and compare the answer with a known result. Revoke the grant and confirm that the next request fails.

## Advanced implementation for sellers

Use these patterns when you sell multiple products, deliver a private method in stages or want to check purchases from your Scalev store. The public calculator above has no account or billing integration.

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

Use simulated customers for development. The managed business API key can reach live store data from Preview. Test a different store, missing ownership, duplicate events and expired access before inviting buyers.
