---
title: "Store files uploaded to your app"
excerpt: "Keep images, PDFs, and other runtime files in your app's private file storage, add them with Apps AI or the CLI, and serve them through your app."
deprecated: false
hidden: false
metadata:
  robots: index
---

Each project includes 1 GB of file storage across Preview and Production. The files stay separate, so copying a file to Production uses storage in both environments. Scalev charges Volt for the daily share of excess storage. See [Apps hosting and Volt](/docs/apps-hosting-billing).

A logo can live in two different places. If you ship it with your app, put it in the static asset directory. If a merchant uploads a new logo through your settings screen, write it to file storage so the change takes effect immediately.

| What you're storing | Where it goes | When it changes |
| --- | --- | --- |
| The app's CSS, JavaScript, fonts, and built-in images | The asset directory in `scalev.json`, usually `dist/` | When you deploy a build to Preview, then publish it to Production |
| Cover images, PDFs, CSV exports, or other files created or uploaded while the app runs | File storage, through the `FILES` binding | Whenever your app writes, replaces, or deletes a file |
| An article's title, owner, and which file belongs to it | SQLite in the app's `App` Durable Object | Store the file's key (for example, `articles/getting-started/attachment`) with the article |

## How file storage works

Each project has private file storage for Preview and separate file storage for Production. Scalev provisions the Cloudflare R2 buckets and manages the credentials. Your app accesses its bucket through `FILES`.

- Your server code reaches it through the `FILES` binding: `env.FILES` in a Worker fetch handler, or `this.env.FILES` inside the `App` Durable Object. Apps built with Apps AI and apps built locally get the same binding.
- Files are stored by key. Your code calls `FILES.put(key, bytes)`, `FILES.get(key)`, and `FILES.delete(key)`. See Cloudflare's [R2 Workers API](https://developers.cloudflare.com/r2/api/workers/workers-api-reference/) for the full interface.
- Files are private. Visitors can only see a file when your app serves it through one of its own routes, so your app decides who can upload or download.
- Preview and Production each have their own files. The same key can hold different files in each environment.
- Files stay when you deploy, publish, or roll back code.

Apps created before file storage existed get the binding the next time you deploy to each environment.

## Add a file with Apps AI

1. In Apps AI, drag the file into the message box and say what it's for, for example "Use this as the homepage cover."
2. Apps AI saves the file to Preview storage and updates your app to use it. The draft shows the result.
3. When you want to share the change, choose **Perbarui Preview** (Update Preview).
4. Before you publish, choose the folder icon, **Preview files**, and then **Copy to Production** next to the file. Then publish the build.

Step 4 matters because Production has its own storage. If you publish first, Production looks for the file in Production storage, and the image stays missing until you copy it. **Copy to Production** needs the **Apps Deploy** permission.

### Ask Apps AI about an image

For feedback only, ask Apps AI a question about the image. Your app stays as it is. For example, drop a screenshot and ask "What text is on the button?" To refer to a file you uploaded earlier, give Apps AI the file's key, which **Preview files** lists. Apps AI can read PNG, JPEG, WebP, and GIF images.

## Upload a file with the CLI

Install the latest Scalev CLI with `npm install -g @scalev/cli@latest`. From a linked project directory, upload a file of up to 10 MiB:

```sh
scalev apps files upload ./cover.png --json
```

The upload goes to Preview storage. The result includes the file's `key`, in the form `uploads/<sha256>/<file name>`. Read the file in your code with that key, for example `await this.env.FILES.get(key)` inside `App`. Add `--content-type` to set the MIME type yourself. To copy the file to Production storage, pass the same key:

```sh
scalev apps files copy-to-production "$FILE_KEY" --json
```

You can copy only files uploaded through Apps AI or the CLI. Files your app writes itself, such as `articles/...` in the example below, stay in the environment that wrote them.

The private draft has read-only access to uploads from Apps AI and the CLI through `FILES.get(key)` and `FILES.head(key)`. To test code that writes files, deploy it to Preview.

## Example: article attachments

This example stores one attachment per article: a cover image, a PDF, or any other file up to 2 MiB. An editor uploads it with an HTTP `PUT` and reads it back with a `GET`. Both requests need an editor token from the `CMS_EDITOR_TOKEN` secret. In a browser-based CMS, use your existing editor session and article permissions instead.

Start with `scalev apps init --template sqlite` in an empty directory, run `npm install`, and replace `src/worker.js` with:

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

To show covers on a public blog, create a public read route that looks up a **published** article and serves only its cover. Keep the editor token check on the upload route. Drafts and private attachments stay behind the editor check.

Every visitor sees the same cover, so let browsers keep it. On Production, Scalev keeps a file like this in the visitor's browser for up to a day, and may serve it from a shared cache for up to an hour. To replace a cover, give the new image its own key. See [Caching](/docs/build-an-app#caching).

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

### Try it in Preview

1. From the app folder, sign in with secrets access. Approve your business in the browser and select or create a project in the terminal.

   ```sh
   scalev auth login --with-secrets
   ```

2. Add the editor token with separate Preview and Production values. You can also use **Settings → Secrets** in the dashboard. See [Use server-side secrets in an app](/docs/hosted-app-secrets).

   ```sh
   scalev apps secrets set CMS_EDITOR_TOKEN --separate
   ```

3. Deploy to Preview with `scalev apps deploy`, and note the Preview URL it prints.
4. Preview is private, so get a Preview token for `curl`. `scalev apps preview token` uses your Scalev login. Set `APP_URL` to your Preview URL.

```sh
APP_URL=https://YOUR-PREVIEW-HOST
PREVIEW_TOKEN=$(scalev apps preview token)
```

5. Upload a file and download it again. Set `CMS_EDITOR_TOKEN` to the Preview value of the editor token. The commands read the headers from standard input, so the tokens stay out of your shell history.

```sh
printf 'Authorization: Bearer %s\nX-Scalev-Preview-Access: %s\n' "$CMS_EDITOR_TOKEN" "$PREVIEW_TOKEN" |
  curl --fail-with-body --header @- --header 'Content-Type: image/png' \
    --upload-file cover.png "$APP_URL/api/articles/first-post/attachment"

printf 'Authorization: Bearer %s\nX-Scalev-Preview-Access: %s\n' "$CMS_EDITOR_TOKEN" "$PREVIEW_TOKEN" |
  curl --fail --header @- --output downloaded.png "$APP_URL/api/articles/first-post/attachment"
cmp cover.png downloaded.png
```

The Preview token lasts one hour. During that hour your app still checks the editor token and returns HTTP 401 if it is missing. Try a PDF or CSV with its matching content type too. Production uses separate storage. Upload the article's attachment there using the Production URL and token.

Locally, `scalev apps dev` keeps files in a separate store under `.scalev/`. This example returns 401 under `scalev apps dev` because only hosted environments receive your secrets. Use hosted Preview for the authenticated steps.


For periodic cleanup, use a [scheduled job](/docs/schedule-background-jobs) and the target environment’s `env.FILES`. Check the keys in Preview before removing any Production data.
