---
title: "Add files and AI summaries to a CMS"
excerpt: "Let an editor attach a file to an article and request an AI summary of the article text."
deprecated: false
hidden: false
metadata:
  robots: index
---

## What you will build

Give a content editor two actions. They can attach a cover image or PDF to an article and request a two-sentence summary of the article text. Only the text goes to the AI provider. This example uses your own provider key. To pay for summaries with your business’s Volt balance, use [AI generation](/docs/generate-with-ai) with `env.AI.text`.

## Before you start

Use Node.js 22 or later and [Scalev CLI](/docs/scalev-cli#install-the-cli). You can test locally with fictional text and a fake provider. For Preview, you need an app with permission to deploy and [manage secrets](/docs/hosted-app-secrets), an editor token and an OpenAI API key. A live summary can incur provider charges, including in Preview.

## How it works

Your trusted editorial client sends its bearer token to the app. The server verifies it before handling either route. The `App` object stores attachment bytes in [FILES](/docs/store-app-files), keeps the key in [SQLite](/docs/apps-database) and calls the [Responses API](https://platform.openai.com/docs/api-reference/responses/create) with a separate server credential.

| Request | Result |
| --- | --- |
| `PUT /api/articles/first-post/attachment` | Replace the attachment, up to 2 MiB |
| `GET /api/articles/first-post/attachment` | Read the private attachment |
| `POST /api/editor/summary` | Summarize the supplied article text |

## 1. Create the summary helper

Start in an empty folder.

```sh
scalev apps init --template sqlite
npm install
```

Save this helper as `src/summary.mjs`. It uses a 30-second timeout and returns only the generated text. The optional `send` argument lets you run a local check without a provider account.

```js
export async function summarize(request, apiKey, send = fetch) {
  if (!apiKey) return new Response(null, { status: 503 });
  const input = await request.json().catch(() => null);
  if (typeof input?.article !== "string" || !input.article.trim() || input.article.length > 12000)
    return new Response(null, { status: 400 });

  try {
    const upstream = await send("https://api.openai.com/v1/responses", {
      method: "POST",
      redirect: "manual",
      headers: { Authorization: "Bearer " + apiKey, "Content-Type": "application/json" },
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
```

## 2. Protect both routes

Replace `src/worker.js` with the following code. This example uses one editor token for a trusted server client. Keep it out of browser JavaScript. In a browser-based CMS, use your existing editor session, CSRF checks and permission checks for each article.

```js
import { DurableObject } from "cloudflare:workers";
import { summarize } from "./summary.mjs";

export class App extends DurableObject {
  async fetch(request) {
    const path = new URL(request.url).pathname;
    const match = /^\/api\/articles\/([a-z0-9-]{1,64})\/attachment$/.exec(path);
    const summary = path === "/api/editor/summary";
    if (!match && !summary) return new Response(null, { status: 404 });

    const token = this.env.CMS_EDITOR_TOKEN;
    const header = request.headers.get("Authorization") || "";
    if (!token || !header.startsWith("Bearer ")) return new Response(null, { status: 401 });
    const digest = value => crypto.subtle.digest("SHA-256", new TextEncoder().encode(value));
    const [provided, expected] = await Promise.all([digest(header.slice(7)), digest(token)]);
    if (!crypto.subtle.timingSafeEqual(provided, expected)) return new Response(null, { status: 401 });

    if (summary) {
      if (request.method !== "POST") return new Response(null, { status: 405, headers: { Allow: "POST" } });
      return summarize(request, this.env.OPENAI_API_KEY);
    }

    const slug = match[1];
    const sql = this.ctx.storage.sql;
    sql.exec("CREATE TABLE IF NOT EXISTS articles (slug TEXT PRIMARY KEY, file_key TEXT NOT NULL)");

    if (request.method === "PUT") {
      const limit = 2 * 1024 * 1024;
      if (Number(request.headers.get("content-length")) > limit) return new Response(null, { status: 413 });
      if (!request.body) return new Response(null, { status: 400 });

      const chunks = [];
      let total = 0;
      for await (const chunk of request.body) {
        total += chunk.byteLength;
        if (total > limit) return new Response(null, { status: 413 });
        chunks.push(chunk);
      }
      const objectKey = `articles/${slug}/attachment`;
      await this.env.FILES.put(objectKey, new Blob(chunks), {
        httpMetadata: { contentType: request.headers.get("content-type") || "application/octet-stream" },
      });
      sql.exec("INSERT OR REPLACE INTO articles (slug, file_key) VALUES (?, ?)", slug, objectKey);
      return Response.json({ slug, objectKey });
    }

    if (request.method !== "GET") {
      return new Response(null, { status: 405, headers: { Allow: "GET, PUT" } });
    }
    const [article] = sql.exec("SELECT file_key FROM articles WHERE slug = ?", slug).toArray();
    const file = article && await this.env.FILES.get(article.file_key);
    if (!file) return new Response(null, { status: 404 });

    // Show PNG images in the browser; download everything else.
    const inline = file.httpMetadata?.contentType === "image/png";
    return new Response(file.body, {
      headers: {
        "Content-Type": inline ? "image/png" : "application/octet-stream",
        "Content-Disposition": inline ? "inline" : "attachment",
        "X-Content-Type-Options": "nosniff",
        "Cache-Control": "private, no-store",
      },
    });
  }
}
```

## Test locally

Save `check.mjs` at the app root and run `node check.mjs`. Empty text must fail without calling the provider. Valid text should return just the summary.

```js
import assert from "node:assert/strict"
import { summarize } from "./src/summary.mjs"

const make = article => new Request("https://local.example/api/editor/summary", {
  method: "POST", body: JSON.stringify({ article })
})
let calls = 0
const fake = async (url, init) => {
  calls++
  assert.equal(JSON.parse(init.body).input, "The shop opens on Saturday.")
  return Response.json({ output: [{ content: [{ type: "output_text", text: "Open Saturday." }] }] })
}
assert.equal((await summarize(make(" "), "test", fake)).status, 400)
assert.equal(calls, 0)
const result = await summarize(make("The shop opens on Saturday."), "test", fake)
assert.deepEqual(await result.json(), { summary: "Open Saturday." })
assert.equal(calls, 1)
```

Run `scalev apps dev` and request `/api/articles/first-post/attachment`. Expect 401 because the local server has no hosted secrets. Keep the check in place. Stop the server with **Ctrl+C**.

## Deploy and verify

Run `scalev apps setup` to link your project, then confirm the target with `scalev apps get`. Add `CMS_EDITOR_TOKEN` and `OPENAI_API_KEY` under [App → Secrets](/docs/hosted-app-secrets#add-a-secret) using separate values per environment. Use a random editor token and a test provider account in Preview. [Deploy to Preview](/docs/deploy-a-hosted-app#deploy-to-preview).

Set `APP_URL` to the Preview URL and load the Preview value of `CMS_EDITOR_TOKEN` into your local shell from your password manager. Use a sample `cover.png` and a version of curl that supports `--json`. The commands pass both headers through standard input. Store these values only in the current shell session.

```sh
APP_URL=https://YOUR-PREVIEW-HOST
PREVIEW_TOKEN=$(scalev apps preview token)
editor_headers() {
  printf 'Authorization: Bearer %s\nX-Scalev-Preview-Access: %s\n' "$CMS_EDITOR_TOKEN" "$PREVIEW_TOKEN"
}
editor_headers | curl --fail-with-body --header @- --header 'Content-Type: image/png' \
  --upload-file cover.png "$APP_URL/api/articles/first-post/attachment"
editor_headers | curl --fail --header @- --output downloaded.png "$APP_URL/api/articles/first-post/attachment"
cmp cover.png downloaded.png
```

The two files should match. With a valid Preview token but no editor token, both routes should return 401. A missing provider key should return 503. When you're ready to make a billable request, try fictional text.

```sh
editor_headers | curl --fail-with-body --header @- --json '{"article":"The shop opens on Saturday. Deliveries resume on Monday."}' \
  "$APP_URL/api/editor/summary"
unset PREVIEW_TOKEN CMS_EDITOR_TOKEN
```

## Before you publish

Limit request sizes and summary frequency per editor. Confirm that the publisher permits sending the article to the provider. Keep drafts private and require editorial review before publishing generated text. Production uses separate files and secrets. Upload attachments to that environment after release.

To show covers on a public blog, create a public read route that looks up a **published** article and serves only its cover. Keep the editor token check on the upload route. Drafts and private attachments stay behind the editor check.

For this optional public route, store a versioned `cover_key` on the published article. Every visitor sees the same cover, so let browsers keep it. On Production, Scalev keeps a file like this in the visitor's browser for up to a day, and may serve it from a shared cache for up to an hour. To replace a cover, give the new image its own key. See [Caching](/docs/apps-runtime#caching).

```js
const cover = await this.env.FILES.get(article.cover_key);
if (!cover) return new Response(null, { status: 404 });
const headers = {
  "Content-Type": "image/png",
  "Cache-Control": "public, max-age=86400",
  ETag: cover.httpEtag,
  "X-Content-Type-Options": "nosniff",
};
if (request.headers.get("If-None-Match") === cover.httpEtag) {
  return new Response(null, { status: 304, headers });
}
return new Response(cover.body, { headers });
```

Use `Cache-Control: private, no-store` for drafts, private attachments, and responses that depend on who is signed in. Reserve public caching for public files.
