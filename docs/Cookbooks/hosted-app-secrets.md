---
title: "Use server-side secrets in a hosted app"
excerpt: "Configure Preview and Production credentials and call an external API from an authenticated CMS."
deprecated: false
hidden: false
metadata:
  robots: index
---
Open **Apps → your project → Settings → Secrets**. Add a name and enter either one value for both environments or a separate value for each. You can do this before your first deployment. After saving, you can see only the name and configuration status. The dashboard, API and CLI cannot return either stored value. Choose **Replace** to rotate Preview, Production, or both. Delete removes the name from both environments.

Hosted Worker handlers read `env.KEY_NAME`. Inside an `App` Durable Object, use `this.env.KEY_NAME`. These bindings are available at runtime in hosted Preview and Production. Publishing and rolling back preserve the current environment's keys. Unpublishing keeps them, and archiving removes them. Private editor drafts and browser code have no access. Anyone who can deploy server-side code can use that environment’s credentials. Read the binding inside the request handler each time you use it. An active app can briefly continue using the previous value after you save a replacement. For a planned rotation, keep the old credential valid at its issuer until a request to the target environment succeeds with the new credential. If a key has been disclosed, revoke it with its issuer immediately. [Cloudflare binding updates](https://developers.cloudflare.com/workers/runtime-apis/bindings/#making-changes-to-bindings)

## Use the CLI or API

The `secrets` commands require Scalev CLI 0.4.0 or later. Check your version with `scalev --version`. If you use an earlier release, manage secrets through the dashboard or API.

Authenticate with `scalev login --with-secrets --business BUSINESS_ID` or a restricted key with the required scopes. Interactive prompts hide the values you enter. For automation, `--stdin` reads one value from standard input. With `--separate --stdin`, supply a JSON object with `preview` and `production` strings.

In a linked project, choose the command that matches the change you want to make.

| Action | CLI example |
|---|---|
| Create a key with one value copied to both environments | `scalev secrets set OPENAI_API_KEY --same` |
| Create a key with separate values | `scalev secrets set OPENAI_API_KEY --separate` |
| Rotate only Preview | `scalev secrets set OPENAI_API_KEY --env preview` |
| Rotate only Production | `scalev secrets set OPENAI_API_KEY --env production` |
| Rotate both, entering different values | `scalev secrets set OPENAI_API_KEY --env both --separate` |
| List configured names and status | `scalev secrets list --json` |
| Delete from both environments | `scalev secrets delete OPENAI_API_KEY` |

For CI with an existing key, inject the new credential into the process environment as `NEW_PREVIEW_KEY`. Pipe it to the CLI so the value stays out of command arguments and shell history.

```sh
node -e 'process.stdout.write(process.env.NEW_PREVIEW_KEY)' | scalev secrets set OPENAI_API_KEY --env preview --stdin
```

The public API lists names at `GET /v3/hosted-apps/{id}/secrets`. Use `POST …/secrets/{name}` to create a pair, `PUT …/secrets/{name}/preview`, `/production`, or `/both` to replace values, and `DELETE …/secrets/{name}` to delete. Send JSON containing `shared` for one value applied to both, or the target environment names as fields. Use `hosted_app:secrets:read` to list names. A rotation requires the write scope for each affected environment, `hosted_app:secrets:preview:write` or `hosted_app:secrets:production:write`. Creating or deleting the pair requires both. MCP supports discovery of names and status only. Enter values directly through Settings, the API, or the CLI.

If the API returns `secret_retry_preview`, `secret_retry_production`, or `secret_retry_both`, re-enter the value for the indicated environment or environments. [List secret names and status](/reference/listhostedappsecrets)

## Call OpenAI from a CMS

Set `CMS_EDITOR_TOKEN` and `OPENAI_API_KEY`. The example authenticates a server-side editorial client before calling OpenAI. Keep the editor token in that client’s secure storage. A browser-based CMS should use its existing authenticated editor session. The HTTPS request has a 30-second application timeout. The dispatcher allows 50 ms of CPU and 50 subrequests per invocation. Network wait time is separate from CPU time.

```js
import { DurableObject } from "cloudflare:workers";

// For an existing CMS, use its server-side editor session and CSRF checks here.
// This standalone example authenticates an editor's server-side client with a bearer token.
export class App extends DurableObject {
  async fetch(request) {
    if (new URL(request.url).pathname !== "/api/editor/summary" || request.method !== "POST")
      return new Response(null, { status: 404 });
    const token = this.env.CMS_EDITOR_TOKEN;
    const header = request.headers.get("Authorization") || "";
    if (!token || !header.startsWith("Bearer ")) return new Response(null, { status: 401 });
    const digest = value => crypto.subtle.digest("SHA-256", new TextEncoder().encode(value));
    const [provided, expected] = await Promise.all([digest(header.slice(7)), digest(token)]);
    if (!crypto.subtle.timingSafeEqual(provided, expected)) return new Response(null, { status: 401 });
    if (!this.env.OPENAI_API_KEY) return new Response(null, { status: 503 });
    const input = await request.json().catch(() => null);
    if (typeof input?.article !== "string" || !input.article.trim() || input.article.length > 12000)
      return new Response(null, { status: 400 });

    try {
      const upstream = await fetch("https://api.openai.com/v1/responses", {
        method: "POST",
        redirect: "manual",
        headers: { Authorization: "Bearer " + this.env.OPENAI_API_KEY, "Content-Type": "application/json" },
        body: JSON.stringify({ model: "gpt-4.1-mini", instructions: "Summarize this article in two sentences.",
          input: input.article, max_output_tokens: 160, store: false }),
        signal: AbortSignal.timeout(30000)
      });
      if (!upstream.ok) return new Response(null, { status: 502 });
      const result = await upstream.json();
      const summary = result.output?.flatMap(item => item.content || [])
        .filter(part => part.type === "output_text").map(part => part.text).join("\n");
      if (!summary) return new Response(null, { status: 502 });
      return Response.json({ summary }, { headers: { "Cache-Control": "private, no-store" } });
    } catch {
      return new Response(null, { status: 502 });
    }
  }
}
```

Send an authenticated `POST /api/editor/summary` with a JSON `article` string. The response contains only the summary. The app owner's OpenAI account pays for requests.
