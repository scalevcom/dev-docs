---
title: "Runtime and configuration"
excerpt: "Choose how Scalev serves your frontend and runs your server code. Configure your build and route requests to the right handler."
deprecated: false
hidden: false
metadata:
  robots: index
---

Use a static build for a browser-only app. Add a Worker when you need server routes, credentials or persistent state. Node.js runs your local build. Your hosted server code runs on Cloudflare Workers. For the starter templates, [build your first app](/docs/build-an-app).

## Supported languages and frameworks

Use Node.js 22 or later for the [CLI](/docs/scalev-cli) and your local or CI build. Choose a stack based on where your code needs to run.

| Stack | Supported? | What to do |
| --- | --- | --- |
| HTML, CSS, and JavaScript | Yes | Serve the files directly. TypeScript works when your build compiles it to browser JavaScript. |
| React, Vue, Svelte, Angular | Yes, as client-side builds | Build the frontend into static files, and set `assets` in `scalev.json` to the output folder. Vite works well. |
| Next.js, Nuxt, Astro | Yes, as static exports | Export or prerender the site at build time. Features that need a server on every request, such as SSR or server actions, need a Worker implementation or a separate backend. |
| JavaScript or TypeScript backend | Yes, on Cloudflare Workers | Set `worker` in `scalev.json` to an entry file. It exports a Durable Object class named `App` whose `fetch(request)` method handles API requests, or, with `"handler": "worker"`, a default export that sends each request to your own Durable Objects. Dependencies must run in the Workers runtime. |
| Node.js servers such as Express, and Python/Django, PHP/Laravel, or Ruby on Rails | External hosting required | Host the backend elsewhere and call it from your frontend, or port its request handlers to a Worker. |

For example, a calculator can run entirely in the browser. A booking tool or editorial CMS can keep shared records in SQLite through `this.ctx.storage.sql` inside `App`, and call an external API with a [secret](/docs/hosted-app-secrets) such as `this.env.OPENAI_API_KEY`.

## Use an existing codebase

Run `scalev apps setup` from the root of your codebase. If the folder is unlinked, choose or create an app in the terminal. In a folder with files, setup skips the starter menu and keeps your source. If you have no `scalev.json`, confirm **Add scalev.json and the Apps skill, keeping my source files**. Set the build command and output paths, keeping the fields the CLI added.

If the folder is already linked, check the target with `scalev apps get`. Use `scalev apps link` to switch apps.

For example, an app that builds into `dist` and uses a Worker can use these settings.

```json
{
  "version": 1,
  "build": "npm run build",
  "assets": "dist",
  "worker": "src/worker.js"
}
```

| Field | What it does |
| --- | --- |
| `version` | The file format. Use `1`. |
| `build` | The command that builds your app. |
| `assets` | The folder your build writes static files to. Defaults to `dist`. |
| `worker` | Optional. The entry file for server-side code. Leave it out for a static app. See [What your server code can use](#what-your-server-code-can-use). |
| `handler` | Optional. `"app"`, the default, serves build files first and sends all other requests to a Durable Object class named `App`. `"worker"` sends them to the worker file's default export. |
| `schedules` | Optional. [Schedule background jobs](/docs/schedule-background-jobs) with named Worker functions. New schedules start on deployment, including Preview by default. |
| `durableObjects` | Optional. Your own Durable Object classes, as binding names mapped to classes the worker file exports, such as `{ "ROOMS": "ChatRoom" }`. |
| `compatibilityDate` | Optional. The Cloudflare Workers compatibility date. Defaults to `2026-05-23`. |

Run `scalev apps link` to save `app_id`, `business` and `api`. Commit `scalev.json` so your team and CI deploy the same app.

The CLI also saves `project_id` for older versions. Existing folders with just `project_id` work as they are. When both fields are present, use the same ID. To change the linked app, run `scalev apps link` again.

When you deploy, the CLI builds on your computer and uploads the result: at most 20 MiB and 5,000 files. It skips dotfiles, `node_modules`, `AGENTS.md`, and `CLAUDE.md`. It refuses symbolic links and database or key files (`.sqlite`, `.db`, `.pem`, `.key`).

For non-interactive setup, see [Scripts, CI and coding agents](/docs/scalev-cli-automation#script-setup).

## What your server code can use

Server code runs on Cloudflare Workers and keeps its data in Durable Objects. It comes in two shapes:

- **One `App` object**, the default. Export a Durable Object class named `App`. Scalev serves build files first and sends all other requests to that object. Every visitor shares its database. Start here for most apps.
- **Your own Durable Objects**. Set `"handler": "worker"` and declare your classes under `durableObjects`. Requests go to the worker file's default export, which sends each one to the object it belongs to, such as one object per chat room, document, or customer. See [Scale with your own Durable Objects](/docs/apps-database#scale-with-your-own-durable-objects).

Your server code has:

- [SQLite](/docs/apps-database) in every Durable Object, through `this.ctx.storage.sql`. Preview and Production each have their own data.
- **File storage** through `env.FILES`, or `this.env.FILES` inside an object. See [Store uploaded files](/docs/store-app-files).
- [AI generation](/docs/generate-with-ai) through `env.AI` in a Worker or `this.env.AI` in the main `App`. Generate text, images, video and speech using your business’s Volt balance.
- **Transactional email** through [`EMAIL`](/docs/send-transactional-email) in supported handlers.
- **Variables**, **app sign-in** and **buyer payments** through server strings, `env.AUTH` and `env.PAYMENTS`. See [App users and payments](/docs/app-users-and-payments).
- **Secrets** through `env.SECRET_NAME`. See [Manage server-side secrets](/docs/hosted-app-secrets).
- **Your Durable Objects** through the bindings you declare in `durableObjects`, and `App`, if you export it, through `env.APP`.

Scalev manages these bindings for each environment. The `AI` binding uses Scalev’s model catalog and Volt billing. Declare Durable Objects in `scalev.json`, keep data in SQLite, and keep files in `FILES`.

Each hosted HTTP request can use up to 1 second of CPU time and 250 subrequests, such as `fetch` calls. CPU time measures active processing. Calls to your own Durable Objects are exempt from the subrequest limit.

[Managed jobs](/docs/schedule-background-jobs) have separate [execution limits](/docs/apps-hosting-billing#limits). Each automatic or manual run gets up to 2 seconds of CPU time and 1,000 subrequests, with a 60-second deadline.

## How Scalev serves requests

Scalev serves each app on its own hostname. Before a request reaches your code, and before a response reaches the browser, Scalev changes a few things. These rules apply on Preview and Production, and on every hostname the app uses. Preview is also private, which adds a few rules of its own. See [Preview only](#preview-only).

### Visitor IP and location

| What you need | Where to read it |
| --- | --- |
| The visitor's IP address | The `cf-connecting-ip` request header. Cloudflare sets it and replaces any value the visitor sends. |
| The visitor's location | [`request.cf`](https://developers.cloudflare.com/workers/runtime-apis/request/#incomingrequestcfproperties), for example `country`, `city`, `region`, `postalCode`, `timezone`, `latitude`, and `longitude`. Cloudflare includes only the fields it can determine. |
| The hostname and path | The request URL: `new URL(request.url)`. |

Scalev removes `x-forwarded-*`, `forwarded`, `true-client-ip`, and the other `cf-*` request headers before your code runs.

```js
import { DurableObject } from "cloudflare:workers";

export class App extends DurableObject {
  async fetch(request) {
    const ip = request.headers.get("cf-connecting-ip");
    const country = request.cf?.country ?? null; // for example "ID"
    // Use ip for rate limits and abuse checks, and country to pick a language or currency.
    return Response.json({ country });
  }
}
```

### Cookies

Each app's cookies stay on its own hostname, apart from other apps and sites:

- Scalev drops any `Domain` attribute from cookies your app sets.
- In the browser, Scalev adds a prefix to the name of each cookie your app sets. Your server code still uses the original name: a cookie set as `cart=abc` comes back to your code as `cart=abc`.
- Your server code receives only the cookies it set. For cookies set by browser JavaScript, such as Meta's `_fbp` and `_fbc`, send any values your server needs in the request body.
- Browser JavaScript sees your server's cookies only under their prefixed names. Set and read cookies in server code, and mark session cookies `HttpOnly`.

To delete a cookie, for example on sign-out, set it again with `Max-Age=0`. Scalev removes `Clear-Site-Data` headers.

### Caching

Scalev sets `Cache-Control` on every response and replaces your app's own value. On Preview, every response gets `private, no-store`. On Production:

| Response | `Cache-Control` |
| --- | --- |
| A static file from your build, such as a script, stylesheet, font, image, audio, video, or PDF file outside `/api/` and `/cms/`, requested anonymously (app cookies and the `Authorization` header both absent) | `public, max-age=0, must-revalidate`. Browsers keep a copy and check that it's current on each visit. |
| An image, audio, video, font, stylesheet, script, or PDF file that your server code returns with `Cache-Control: public, max-age=N` or `private, max-age=N`, such as an upload from `FILES`. Use an anonymous request (app cookies and the `Authorization` header both absent). Omit `Set-Cookie` from the response and limit `Vary` to `Accept-Encoding`. | `private, max-age=N`, at most one day (86,400 seconds). Send an `ETag` too, so the browser can check the file once the copy expires. With `public` or `s-maxage=N`, Scalev can serve files up to 10 MB directly from a shared cache for up to an hour. |
| Everything else, including HTML pages, JSON and other API responses, and any response that sets a cookie | `private, no-store` |

Publishing, rolling back, or unpublishing starts a fresh shared cache. A file you delete or replace can still load from the shared cache for up to an hour, and from a browser that already has it until its `max-age` runs out. To change a file, give each version its own key or URL. Send `private, max-age=N` for a file that only the visitor's browser may keep.

Two things often stop a file from being cached:

- **The wrong content type.** Return the file's real `Content-Type`, such as `image/webp` or `font/woff2`. A file sent as `application/octet-stream`, or with the `Content-Type` header omitted, gets `private, no-store`. For a file from `FILES`, use the type stored with it: `object.httpMetadata.contentType`.
- **Your app's cookies on file requests.** An app cookie makes the request bypass both browser and shared caching. Give sign-in and session cookies a `Path` that leaves out your file URLs, such as `Path=/admin`.

#### Check that a file is cached

On Production, request the file twice with GET and read the `Server-Timing` response header, in your browser's developer tools or with `curl -s -o /dev/null -D - URL`. Its `scalev-cache` entry says what the shared cache did:

| `Server-Timing` entry | Meaning |
| --- | --- |
| `scalev-cache;desc=store` | Your code ran and Scalev started a background cache write. A later hit confirms storage. |
| `scalev-cache;desc=hit` | Scalev served the file directly from the shared cache. |
| `scalev-cache;desc=miss` | Your code ran. Scalev skipped storage for this response. Check the rules above. |
| `scalev-cache;desc=bypass` | Scalev bypassed the shared cache because the request included app cookies, `Authorization` or `Range`, or used a method other than GET or HEAD. |

Each Cloudflare location keeps its own copy, so the first request through a location shows `store`. `curl -I` sends HEAD, which can read a cached file. Use GET to populate the cache.

For a miss or bypass, look for an additional `scalev-cache-reason` entry in `Server-Timing`. For example, `private` means the app requested browser-only caching, `missing-ttl` means the cache needs a valid lifetime, and `cookie` means the request included an app cookie. `unsupported-type` and `oversized` describe the file response. A streamed response of unknown size can exceed the 10 MiB limit after a write starts.

For a public blog image, use the same anonymous GET twice on each Production domain. Each hostname has its own cache. A browser-facing `private, max-age=60` can accompany a shared hit. Use `scalev-cache` to check the shared cache.

```sh
for i in 1 2; do
  curl -sS -o /dev/null -D - https://your-app.scalev.app/api/media/IMAGE_ID | grep -iE '^(cache-control|server-timing):'
done
```

### Response headers Scalev removes

Scalev removes these headers from your app's responses: `Clear-Site-Data`, `Strict-Transport-Security`, `Alt-Svc`, `Report-To`, `Reporting-Endpoints`, `NEL`, `Service-Worker-Allowed`, and the CDN cache headers `CDN-Cache-Control`, `Cloudflare-CDN-Cache-Control`, `Surrogate-Control`, and `Cache-Tag`. It adds `Server-Timing` entries whose names start with `scalev-`.

### Preview only

Preview is private. Scalev checks access before a request reaches your code. This covers every request, including files and API calls.

- **Preview checks access before running your code.** HTTP 401 with the `X-Scalev-Preview: locked` header and Scalev's access page means the caller needs Preview access. Point webhooks and external server integrations at Production.
- **Coding agents and scripts use the CLI.** `scalev apps preview open` opens Preview in a browser, and `scalev apps preview fetch PATH` calls it. Both use your Scalev login, so nobody types an access code. See [Open Preview from the CLI](/docs/deploy-a-hosted-app#open-preview-from-the-cli).
- **Browser access lasts one hour.** After that, `fetch` calls from a page that's already open get HTTP 401 and the access page. Reloading the page asks for access again.
- **Scalev handles Preview credentials.** Scalev removes its access cookie and the `X-Scalev-Preview-Access` header before forwarding the request. Your app receives only the cookies it set.
- **`preview_code` is reserved.** Scalev removes this query parameter before your code runs. Choose a different name for your app's parameters.
- **Preview responses are private.** Every Preview response gets `Cache-Control: private, no-store`.

### WebSockets

Your app can accept WebSocket connections on Preview and Production. Answer the upgrade request inside a Durable Object, as described in [Scale with your own Durable Objects](/docs/apps-database#scale-with-your-own-durable-objects). Each connection counts as one hosting request when it opens. On Preview, the access check covers the handshake: a page that has Preview access can connect, and a script sends the token from `scalev apps preview token` in the `X-Scalev-Preview-Access` header.

### Other rules

- **Apps run online.** Scalev blocks service worker registration, including offline PWA support.
- **Reserved paths.** Scalev uses `/.scalev/ready` to check that a deployment is ready, and `/.scalev/preview-unlock` for Preview access. Choose distinct paths for your app.

## Try a cookbook

[Host an MCP server](/docs/host-an-mcp-server) with a Worker handler or [build a real-time chat app](/docs/build-a-real-time-app-with-durable-objects) with WebSockets.
