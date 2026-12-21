---
title: "Host an MCP server"
excerpt: "Give an AI client a tool for calculating coffee orders. Add a Stockroom skill and verify the result in a real client."
deprecated: false
hidden: false
metadata:
  robots: index
---

## What you will build

A coffee seller wants an assistant to answer “How many cases should I buy for the next 14 days?” The seller can host a Model Context Protocol (MCP) server at `https://your-app.example/mcp`. The assistant connects to that address, reads the purchasing rules and calls a calculator.

This cookbook uses public, fictional inventory. To sell access, continue with [Sell skills over MCP](/docs/sell-mcp-skills). To give an assistant access to your own Scalev business, use the [Scalev MCP connector](/docs/scalev-mcp-connector).

## Before you start

Use Node.js 22 or later, [Scalev CLI](/docs/scalev-cli#install-the-cli), an empty folder and a desktop MCP client. You can run the tool locally before creating an app.

If you use a coding agent, [install the `scalev-apps-mcp` skill](/docs/scalev-cli-automation#install-skills-for-your-agent) in your project. Only the developer needs the coding skill. Buyers connect to your server with their AI client.

Try this prompt with your coding agent.

> Build a read-only MCP server for my Scalev App. Start with fictional coffee inventory and a restock calculator. Add a skill explaining how to use it. Check both a client that reads skills and one that calls tools. Test locally before deploying.

## How it works

The client sends Streamable HTTP requests to `/mcp`. Your [Worker](/docs/apps-runtime) validates each tool call and returns a result. Decide how much the client should receive.

| What you offer | What the assistant receives |
| --- | --- |
| A calculator or lookup | A tool with typed inputs and a result |
| A method the buyer can keep | A skill with a `SKILL.md` guide and any supporting files |
| Access to a private service | An authorized tool that runs the method on your server and returns the result |

Buyers can keep instructions they have already read. Revoking access stops future requests. If you sell ongoing access to a proprietary calculation, keep the calculation in your Worker.

## 1. Create the calculator

```sh
npm init -y
npm install @modelcontextprotocol/server@2.5.0 zod@4
```

Create `scalev.json` in the project root. For an existing app, keep the existing app ID, build and routes. Add the handler to your Worker.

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

## 2. Deliver a skill over MCP

The calculator above exposes one tool. To add a skill, follow the [runnable Stockroom example](https://github.com/scalevcom/skills/blob/main/skills/scalev-apps-mcp/references/stockroom.md). Install the example’s client dependency, add its `build` command to `scalev.json` and use its packaging script and complete Worker in place of the calculator-only Worker. It includes an SDK check. If you installed the coding skill, open `.agents/skills/scalev-apps-mcp/references/stockroom.md` locally.

1. Put your instructions in `skills/restock-planning/SKILL.md`. Give the skill a matching name and describe when the assistant should use it. Put the purchasing rules in `references/purchasing.md` inside that skill.
2. Validate and package only the files you intend to serve. Keep them outside the public asset directory. Resolve requests against an exact list of allowed files.
3. For clients that support the [MCP Skills extension](https://skills.extensions.modelcontextprotocol.io/specification/beta/skills), implement `skills/list` and `skills/get`. The client reads files with `resources/read`.
4. For clients that only call tools, offer `list_skills`, `get_skill` and `get_skill_resource` over the same content. These are tool names you define. Apply the same permissions on both paths.

An assistant reads the method and chooses which tools to call. Your server enforces input limits, permissions and any business rules, even if the assistant skips the instructions.

## Test locally

Start the app with `scalev apps dev`. Add `/mcp` to the URL the CLI prints, usually `http://127.0.0.1:8792/mcp`. In a desktop MCP client on the same computer, add a **Streamable HTTP** server with that address. This example accepts native clients and same-origin browser requests. A cloud-only client cannot reach your loopback address.

Ask the assistant to call `calculate_restock` for 14 days. Check the tool call and the answer. The shop needs 48 bags including the buffer. After subtracting the 12 bags in stock, the result is **6 cases or 36 bags**. A request for zero days should fail.

If you added the skill, run the Stockroom SDK check and ask the assistant to read `references/purchasing.md` before calling the calculator. Inspect the actual calls to distinguish a native skill read from a compatibility tool call. A correct number alone doesn't prove that the client retrieved the policy.

## Deploy and verify

From the project folder, run `scalev apps setup` to link an app and check that `scalev.json` still points to your Worker. [Deploy to Preview](/docs/deploy-a-hosted-app) with `scalev apps deploy --json`. Save the deployment ID. Preview checks access before your Worker runs. Use a Preview-aware test client or the CLI to check the route.

```sh
scalev apps preview fetch /mcp --method POST \
  --header 'Content-Type: application/json' \
  --header 'Accept: application/json, text/event-stream' \
  --data '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-11-25","capabilities":{},"clientInfo":{"name":"check","version":"1"}}}'
```

Look for the server name `coffee-demo` in the initialization result. A 401 with `X-Scalev-Preview: locked` means the request stopped at Preview access control.

## Before you publish

Keep private files, credentials and customer records out of the public example. Set request limits, restrict browser origins and check that your build directory contains only intended public assets. For a protected service, [add buyer authorization](/docs/sell-mcp-skills) first.

To publish the public calculator, run `scalev apps publish --deployment DEPLOYMENT_ID`. Append `/mcp` to the returned Production URL. Connect a fresh AI client without Preview credentials, repeat the 14-day calculation and check that zero days still fails.
