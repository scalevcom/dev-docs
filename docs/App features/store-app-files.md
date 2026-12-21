---
title: "Store uploaded files"
excerpt: "Use private storage for images, documents and other files that change after deployment."
deprecated: false
hidden: false
metadata:
  robots: index
---

Each app includes 1 GB of file storage across Preview and Production. The files stay separate, so copying a file to Production uses storage in both environments. Scalev charges Volt for the daily share of excess storage. See [Hosting, limits and Volt](/docs/apps-hosting-billing).

A logo can live in two different places. If you ship it with your app, put it in the static asset directory. If a merchant uploads a new logo through your settings screen, write it to file storage so the change takes effect immediately.

| What you're storing | Where it goes | When it changes |
| --- | --- | --- |
| The app's CSS, JavaScript, fonts, and built-in images | The asset directory in `scalev.json`, usually `dist/` | When you deploy a build to Preview, then publish it to Production |
| Cover images, PDFs, CSV exports, or other files created or uploaded while the app runs | File storage, through the `FILES` binding | Whenever your app writes, replaces, or deletes a file |
| An article's title, owner, and which file belongs to it | SQLite in the app's `App` Durable Object | Store the file's key (for example, `articles/getting-started/attachment`) with the article |

## How file storage works

Each app has private file storage for Preview and separate file storage for Production. Scalev provisions the Cloudflare R2 buckets and manages the credentials. Your app accesses its bucket through `FILES`.

- Your server code reaches it through the `FILES` binding: `env.FILES` in a Worker fetch handler, or `this.env.FILES` inside the `App` Durable Object. Apps built with Apps AI and apps built locally get the same binding.
- Files are stored by key. Your code calls `FILES.put(key, bytes)`, `FILES.get(key)`, and `FILES.delete(key)`. See Cloudflare's [R2 Workers API](https://developers.cloudflare.com/r2/api/workers/workers-api-reference/) for the full interface.
- Files are private. Visitors can only see a file when your app serves it through one of its own routes, so your app decides who can upload or download.
- Preview and Production each have their own files. The same key can hold different files in each environment.
- Files stay when you deploy, publish, or roll back code.

Apps created before file storage existed get the binding the next time you deploy to each environment.

## Add a file with Apps AI

1. In Apps AI, drag the file into the message box and say what it's for, for example "Use this as the homepage cover."
2. Apps AI saves the file to Preview storage and updates your app to use it. The draft shows the result.
3. On the dashboard’s **App** tab, choose **Buat Preview** for the first build or **Perbarui Preview** to update an existing Preview.
4. Back in Apps AI, choose the folder icon to open **Preview files**. Choose **Copy to Production** next to the file before you publish the build.

Step 4 matters because Production has its own storage. If you publish first, Production looks for the file in Production storage, and the image stays missing until you copy it. **Copy to Production** needs the **Apps Deploy** permission.

### Ask Apps AI about an image

For feedback only, ask Apps AI a question about the image. Your app stays as it is. For example, drop a screenshot and ask "What text is on the button?" To refer to a file you uploaded earlier, give Apps AI the file's key, which **Preview files** lists. Apps AI can read PNG, JPEG, WebP, and GIF images.

## Upload a file with the CLI

First [install the CLI](/docs/scalev-cli#install-the-cli). From a linked app directory, upload a file of up to 10 MiB:

```sh
scalev apps files upload ./cover.png --json
```

The upload goes to Preview storage. The result includes the file's `key`, in the form `uploads/<sha256>/<file name>`. Read the file in your code with that key, for example `await this.env.FILES.get(key)` inside `App`. Add `--content-type` to set the MIME type yourself. To copy the file to Production storage, pass the same key:

```sh
scalev apps files copy-to-production "$FILE_KEY" --json
```

You can copy only files uploaded through Apps AI or the CLI. Files your app writes itself, such as `articles/...` in the example below, stay in the environment that wrote them.

The private draft has read-only access to uploads from Apps AI and the CLI through `FILES.get(key)` and `FILES.head(key)`. To test code that writes files, deploy it to Preview.

## Serve a file from your app

After checking the visitor's access, read the key from a trusted [database record](/docs/apps-database). Return a download from your handler.

```js
const file = await this.env.FILES.get(article.file_key)
if (!file) return new Response(null, { status: 404 })
return new Response(file.body, {
  headers: {
    "Content-Type": "application/octet-stream",
    "Content-Disposition": "attachment",
    "Cache-Control": "private, no-store",
    "X-Content-Type-Options": "nosniff"
  }
})
```

For public images, see [caching and versioned URLs](/docs/apps-runtime#caching). For periodic cleanup, use a [scheduled job](/docs/schedule-background-jobs) and that environment’s `env.FILES`. Check keys in Preview before deleting Production data.

## Try a cookbook

[Add files and AI summaries to a CMS](/docs/article-cms) to upload, authorize and download an article attachment.
