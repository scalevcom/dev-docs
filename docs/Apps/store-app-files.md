---
title: "Store files uploaded to your app"
excerpt: "Use the FILES binding for uploads, keep object keys in SQLite, and serve files through your app."
deprecated: false
hidden: false
metadata:
  robots: index
---

A logo can live in two different places. If you ship it with your app, put it in the static asset directory. If a merchant uploads a new logo through your settings screen, write it to `FILES` so the change takes effect immediately.

| What you're storing | Where it goes | When it changes |
| --- | --- | --- |
| The app's CSS, JavaScript, fonts, and built-in images | The asset directory in `scalev.json`, usually `dist/` | Deploy a build to Preview, then publish it to Production. |
| Cover images, PDFs, CSV exports, or other files created or uploaded at runtime | The server-side `FILES` binding | Your app writes, reads, replaces, or deletes an object while running. |
| An article's title, owner, and file reference | SQLite in the app's `App` Durable Object | Store the object key (for example, `articles/getting-started/attachment`) with the article. |

## Access file storage

Scalev manages a private Cloudflare R2 bucket for each project and hosted environment. In a Worker fetch handler the binding is `env.FILES`. Inside the named `App` Durable Object it is `this.env.FILES`. You get the same binding whether you edit with Apps AI or a local coding agent. Existing apps receive it on the next explicit deployment to each environment. You don't need a Cloudflare account, a bucket name, or an R2 API key.

Your app decides who can upload or download. Its server can call `FILES.put(key, bytes)`, `FILES.get(key)`, and `FILES.delete(key)`. The binding selects one bucket for the running project and environment. The same key can hold different bytes in hosted Preview and Production. Each environment keeps its files across deployments and code rollbacks. [R2 Workers API](https://developers.cloudflare.com/r2/api/workers/workers-api-reference/)

## Use an image from Apps AI

1. Drop the image into the **Apps AI message box**. When its thumbnail appears, type “Use this as my homepage cover” and send the message.
2. Apps AI uploads the file to this project's Preview storage and receives its object key. Once the agent uses the key in your draft, the editor pane shows the cover. For example, the app can serve the image at `/cover` and use `<img src="/cover">` on the homepage. You can find the key under **Preview files**.
3. Choose **Update Preview** when you want the shareable **Preview** URL to show the draft.
4. When you want the same file in Production, open **Preview files** and choose **Copy to Production** beside that file. This copies the bytes under the same key. Publish the code separately when you want the Production app to use the new route.

You can also ask a visual question about a Preview upload. For example, drop a screenshot and ask “What text is on the button?” For an image you uploaded earlier from Apps AI or the CLI, include its exact key from **Preview files**. Apps AI reads the image from this project’s Preview storage when it needs to see the pixels. It can inspect PNG, JPEG, WebP and GIF files. A visual question by itself requires no code change or deployment.

## Upload from a local coding agent

From a linked project, run the following with a Scalev CLI that includes the `files` command. The upload accepts nonempty files up to 10 MiB, including images, PDFs, and CSVs.

```sh
scalev files upload ./cover.png --json
```

Use the returned `key` to read the file in your app, for example with `await this.env.FILES.get(key)` inside `App`. An object key identifies a private file. Your app exposes it to readers through an HTTP route. To copy just this file to Production, supply the exact key from the upload result.

```sh
scalev files copy-to-production "$FILE_KEY" --json
```

The private editor supports read-only `FILES.get(key)` and `FILES.head(key)` for uploads made through Apps AI or the CLI. Use the exact key returned for this project. To test writes from your app, deploy to hosted Preview. The example below lets an authenticated CMS editor upload a file with an HTTP `PUT` and retrieve it with a `GET`.

## Build an article attachment endpoint

Start with `scalev init --template sqlite` in an empty directory and run `npm install`. Replace `src/worker.js` with the following example. It keeps one attachment per article slug. An authenticated editor can upload a cover image, PDF, or other file up to 2 MiB. Both upload and download require an editor token in this example. In a browser-based CMS, use your existing editor session and article permissions. Keep the token in server-side clients.

```js
import { DurableObject } from "cloudflare:workers";

export class App extends DurableObject {
  async fetch(request) {
    const path = new URL(request.url).pathname;
    const match = /^\/api\/articles\/([a-z0-9-]{1,64})\/attachment$/.exec(path);
    if (!match) return new Response(null, { status: 404 });

    const token = this.env.CMS_EDITOR_TOKEN;
    if (!token || request.headers.get("authorization") !== `Bearer ${token}`) {
      return new Response(null, { status: 401, headers: { "Cache-Control": "no-store" } });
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

    const isCover = file.httpMetadata?.contentType === "image/png";
    return new Response(file.body, {
      headers: {
        "Content-Type": isCover ? "image/png" : "application/octet-stream",
        "Content-Disposition": isCover ? "inline" : "attachment",
        "X-Content-Type-Options": "nosniff",
        "Cache-Control": "private, no-store",
      },
    });
  }
}
```

To display a cover on a public blog, add a read route that looks up the **published** article in SQLite and serves its referenced cover. This lets readers see that cover while drafts and private attachments stay behind your app's authorization checks.

## Try it in Preview

1. Log in with `scalev login --with-secrets --business BUSINESS_ID`, then run `scalev link --project PROJECT_ID`.
2. Run `scalev secrets set CMS_EDITOR_TOKEN --separate` and enter dedicated Preview and Production values at the hidden prompts. You can also use **Project → Settings → Secrets**. [Manage app secrets](/docs/hosted-app-secrets)
3. Run `scalev deploy`. In Apps AI, use **Update Preview** for the same hosted environment. Set `APP_URL` below to the returned Preview URL. The private editor draft uses a separate runtime.
4. Set `CMS_EDITOR_TOKEN` in your shell to the Preview token, then upload a file from your computer. The command below reads the header from standard input. Replace `cover.png` with your own file.

```sh
APP_URL=https://YOUR-PREVIEW-HOST
printf 'Authorization: Bearer %s\n' "$CMS_EDITOR_TOKEN" |
  curl --fail-with-body --header @- --header 'Content-Type: image/png' \
    --upload-file cover.png "$APP_URL/api/articles/first-post/attachment"

printf 'Authorization: Bearer %s\n' "$CMS_EDITOR_TOKEN" |
  curl --fail --header @- --output downloaded.png "$APP_URL/api/articles/first-post/attachment"
cmp cover.png downloaded.png
```

Repeat the upload with a PDF or CSV and the matching content type. A request without the editor token returns HTTP 401. To test Production, run `scalev publish --deployment DEPLOYMENT_ID` and use the Production URL and token. The article has no attachment there until you upload one to Production.

For local iteration, `scalev dev` in a CLI version that supports `FILES` uses separate local file storage under `.scalev/`. Hosted secrets stay in their hosted environments, so the example returns 401 locally without a local editor credential. Use hosted Preview for the authenticated steps above.
