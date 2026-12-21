---
title: "Build an app"
excerpt: "Create an app, build it with Apps AI or on your computer, work on the same source from both, and check what the hosting runtime supports."
deprecated: false
hidden: false
metadata:
  robots: index
---

Every app keeps its source code in a Git repository that Scalev hosts for the app. Apps AI and your own tools work on that same repository, so you can start in Apps AI and continue on your computer, or the other way around.

The Apps dashboard is in Indonesian. This page shows each label as it appears, with its meaning in parentheses.

For private business data, [use the Scalev API in Apps](/docs/use-the-scalev-api-in-apps). Choose a restricted key for your business or OAuth for other merchants.

## Create an app

Working on your computer? [Start in the terminal](#build-on-your-computer) to create the app as you sign in. To start in the dashboard instead, follow these steps.

1. Open **Apps** and choose **Buat app** (Create app).
2. Enter a name in **Nama app** (App name) and choose **Buat app** (Create app).

Check **Apps** for your business’s active app limit. Each app gets its own [hosting allowances](/docs/apps-hosting-billing). [Move an app to Sampah](/docs/deploy-a-hosted-app#delete-or-restore-a-app) to free a slot. You have 24 hours to restore it.

The app's Production address comes from its name when you create it. For example, "Print Quote" becomes `print-quote.scalev.app`. The address stays the same when you rename the app.

## Build with Apps AI

On the app page, choose **Buka Apps AI** (Open Apps AI). Describe what you want in the message box. Apps AI edits the code and shows the result in a private draft that only members of your business can open.

- Each request that changes files saves one Git commit to the app's default branch, so you can pull Apps AI's work onto your computer later.
- The **Billing** tab shows editing costs under **Volt untuk AI**. Hosting above the free allowances appears separately under **Volt untuk Hosting**.
- The draft runs apart from Preview and Production. It has read-only access to uploaded files. Only hosted Preview and Production receive your app's secrets.

When you want someone else to try the draft, deploy it to Preview and share it with **Bagikan Preview** (Share Preview). See [Share a Preview](/docs/deploy-a-hosted-app#share-a-preview).

## Build on your computer

You need Node.js 22 or later and the latest [Scalev CLI](/docs/scalev-cli). Run `scalev help` to list command groups or `scalev help apps` to see Apps commands. Apps commands start with `scalev apps`. To edit a landing page or checkout, use [Scalev Pages](/docs/landing-pages-cli).

```sh
npm install -g @scalev/cli@latest
```

Run `scalev apps list` from any folder to find app IDs. Run `scalev apps get APP_ID` for details and `scalev apps versions APP_ID` for commits and builds. See the [CLI command reference](/docs/scalev-cli-commands#apps-apps-and-usage) for app settings, usage and deployment history.

### Start a new app

Run `scalev apps setup` in an empty folder to choose or create an app by name.

```sh
mkdir my-app
cd my-app
scalev apps setup
```

1. Sign in through the browser and approve the businesses you want the CLI to access.
2. Go back to the terminal. If you approved one business, the CLI selects it automatically. If you approved several, type the number next to the business you want.
3. Choose **Create a new app** and enter a name, or select an existing app by name.
4. For a new app, choose **Static website** for a browser app, **Server with SQLite** for an API and a database, or **Real-time app with Durable Objects** for a chat with one Durable Object per room.

The CLI creates the starter files and links the folder. Install the dependencies and run the app locally.

```sh
npm install
scalev apps dev
```

Open `http://localhost:8792`. The app runs on your computer until you [deploy to Preview](/docs/deploy-a-hosted-app).

To go straight to a new app, run `scalev apps create`. To connect this folder to an existing app, run `scalev apps link`. You can enter `0` at a menu to stop. Once you've selected a business, the CLI remembers it even if you skip app setup. Use `scalev auth login` to sign in only. Signing in again keeps an existing folder linked to the same app.

For a step-by-step example, [build a CRUD app](/docs/build-a-crud-app) with the SQLite template. You'll add a browser form and four API routes to create, read, update, and delete tasks.

### Use an existing codebase

Run `scalev apps setup` from the root of your codebase. Choose or create an app. The CLI keeps your source files and existing build settings. When prompted, let the CLI create `scalev.json`. Set the build command and output paths for your app, keeping the fields the CLI added.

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

### Script setup

Interactive prompts run in a terminal. JSON mode and non-interactive sessions skip the menus. For scripts with a known target, `scalev auth login --business BUSINESS_ID` signs in to that business through the browser and returns control to the script. Use `scalev apps init --template static` to create starter files separately. In a folder with `scalev.json`, use `scalev apps link --app APP_ID` to select a known app or `scalev apps create --name "Editorial CMS"` to create one. For unattended deployments, use a [restricted API key](/docs/deploy-a-hosted-app).

### Use a coding agent

The app page's **Coding agent & CLI** card has a prompt to copy into Claude Code, Codex, Cursor, or another coding agent. It has this app's CLI commands and tells the agent to install the `scalev-apps` skill.

The skill teaches a coding agent how to build, test, and deploy a Scalev app: choosing a stack, the rules in [How Scalev serves requests](#how-scalev-serves-requests), the CLI, Preview, and GitHub Actions. The CLI installs the bundled Apps skill during guided setup or when you run `scalev apps init`, `scalev apps link`, or `scalev apps git clone`. It goes in `.claude/skills/scalev-apps` for Claude Code and `.agents/skills/scalev-apps` for Codex, Cursor, and other agents, with a `.gitignore` that keeps it out of your repository. Run `scalev skill update` to refresh installed skills and keep your current CLI version. Add `--global` to install or update skills in your home directory.

| Task | Command |
| --- | --- |
| List official skills | `scalev skill list` |
| Install the latest Apps skill | `scalev skill install scalev-apps` |
| Build [your own MCP server](/docs/host-an-mcp-server) or sell skills | `scalev skill install scalev-apps-mcp` |
| Install the bundled Apps skill offline | `scalev skill install` |
| Install the skill for HTML Mode landing pages and checkout flows | `scalev skill install scalev-pages` |
| Install all official skills | `scalev skill install --all` |
| Update skills installed in your home directory | `scalev skill update --global` |
| Install it as a Claude Code plugin, with the Scalev MCP server | `/plugin marketplace add scalevcom/skills`, then `/plugin install scalev-apps@scalev` |
| Install it with the `skills` CLI | `npx skills add scalevcom/skills` |

Named installs and updates use the public skills at [scalevcom/skills](https://github.com/scalevcom/skills).

## Work on the same source with Git

To work on existing source, including Apps AI's commits, start in an empty folder. Run `scalev apps setup`. Select the app by name and choose **Clone existing source with Git**. The CLI clones into the current folder and links it to the app.

If the source is already on your computer, [link the existing codebase](#use-an-existing-codebase) first. From that Git repository, add the Scalev remote and push.

```sh
scalev apps git remote add
git push -u scalev HEAD:main
```

The CLI sets up Git sign-in for the linked app. Pushing needs the **Apps Update** permission.

Pushing a commit changes the draft only. Preview changes when you deploy, or on every commit if you turn on [automatic Preview](/docs/deploy-a-hosted-app#deploy-to-preview-automatically). Production changes only when you publish.

### Connect a GitHub repository

If your team works in GitHub, you can make a GitHub repository the app's source instead.

1. On the app page, in the **Source code** card, find **Connect GitHub (opsional)** (optional) and choose **Connect GitHub**.
2. Sign in to GitHub. To install the **Scalev Apps Source** GitHub App for the first time on the account or organization that owns the repository, choose **Install di GitHub** (Install on GitHub) and give it access to the repository.
3. In **Pilih repository GitHub** (Choose a GitHub repository), choose **Connect** next to the repository. The list shows only private repositories you administer.

Before you connect:

- `scalev.json` must be at the root of the repository.
- An empty repository is filled with the app's current source. Scalev imports an existing repository into an empty app. If both already have commits, one history must be a direct continuation of the other.
- If a GitHub Actions workflow runs `scalev apps deploy` or `scalev apps publish` on every push, change its trigger to `workflow_dispatch`, or remove it. Complete this step before connecting the repository. To keep Preview current on every push, use [automatic Preview](/docs/deploy-a-hosted-app#deploy-to-preview-automatically) instead.

While GitHub is connected, push to GitHub. The Scalev remote stops accepting pushes. Apps AI reads the GitHub branch before each request. If the branch moves during a request, or branch protection blocks the commit, Apps AI commits to a `scalev/ai-...` branch and opens a pull request for you to review.

To go back to the Scalev remote, choose **Disconnect GitHub**. Scalev's copy must be up to date with GitHub first. After you disconnect, the Scalev remote accepts pushes again, starting from the last synced commit.

## Supported languages and frameworks

Apps hosts static websites, browser apps, and web apps with a server-side API. Your build's static files are served to the browser. Server code runs on Cloudflare Workers. Node.js 22 or later runs the CLI and your build, on your computer or in CI.

| Stack | Supported? | What to do |
| --- | --- | --- |
| HTML, CSS, and JavaScript | Yes | Serve the files directly. TypeScript works when your build compiles it to browser JavaScript. |
| React, Vue, Svelte, Angular | Yes, as client-side builds | Build the frontend into static files, and set `assets` in `scalev.json` to the output folder. Vite works well. |
| Next.js, Nuxt, Astro | Yes, as static exports | Export or prerender the site at build time. Features that need a server on every request, such as SSR or server actions, need a Worker implementation or a separate backend. |
| JavaScript or TypeScript backend | Yes, on Cloudflare Workers | Set `worker` in `scalev.json` to an entry file. It exports a Durable Object class named `App` whose `fetch(request)` method handles API requests, or, with `"handler": "worker"`, a default export that sends each request to your own Durable Objects. Dependencies must run in the Workers runtime. |
| Node.js servers such as Express, and Python/Django, PHP/Laravel, or Ruby on Rails | External hosting required | Host the backend elsewhere and call it from your frontend, or port its request handlers to a Worker. |

For example, a calculator can run entirely in the browser. A booking tool or editorial CMS can keep shared records in SQLite through `this.ctx.storage.sql` inside `App`, and call an external API with a [secret](/docs/hosted-app-secrets) such as `this.env.OPENAI_API_KEY`.

## What your server code can use

Server code runs on Cloudflare Workers and keeps its data in Durable Objects. It comes in two shapes:

- **One `App` object**, the default. Export a Durable Object class named `App`. Scalev serves build files first and sends all other requests to that object. Every visitor shares its database. Start here for most apps.
- **Your own Durable Objects**. Set `"handler": "worker"` and declare your classes under `durableObjects`. Requests go to the worker file's default export, which sends each one to the object it belongs to, such as one object per chat room, document, or customer. See [Scale with your own Durable Objects](#scale-with-your-own-durable-objects).

Your server code has:

- **SQLite** in every Durable Object, through `this.ctx.storage.sql`. Preview and Production each have their own data.
- **File storage** through `env.FILES`, or `this.env.FILES` inside an object. See [Store files uploaded to your app](/docs/store-app-files).
- **Secrets** through `env.SECRET_NAME`. See [Use server-side secrets in an app](/docs/hosted-app-secrets).
- **Your Durable Objects** through the bindings you declare in `durableObjects`, and `App`, if you export it, through `env.APP`.

Scalev provides only the listed bindings. Additional bindings such as D1, KV, Queues, and Workers AI stay undefined even when declared in `wrangler.toml` or `wrangler.jsonc`. Declare Durable Objects in `scalev.json`, keep data in SQLite, and keep files in `FILES`.

Each hosted HTTP request can use up to 1 second of CPU time and 250 subrequests, such as `fetch` calls. CPU time measures active processing. Calls to your own Durable Objects are exempt from the subrequest limit.

[Managed jobs](/docs/schedule-background-jobs) have separate [execution limits](/docs/deploy-a-hosted-app#limits). Each automatic or manual run gets up to 2 seconds of CPU time and 1,000 subrequests, with a 60-second deadline.

### Scale with your own Durable Objects

One Durable Object handles about 1,000 requests a second. When one shared `App` would be too busy, or you need WebSockets per room, give each room, document, or customer its own object. Objects run independently, so the app grows with the number of objects.

```json
{
  "version": 1,
  "build": "npm run build",
  "assets": "dist",
  "worker": "src/worker.js",
  "handler": "worker",
  "durableObjects": { "ROOMS": "ChatRoom" }
}
```

```js
import { DurableObject } from "cloudflare:workers";

export class ChatRoom extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    ctx.storage.sql.exec("CREATE TABLE IF NOT EXISTS messages (body TEXT NOT NULL)");
  }

  // A method you call from the worker, as if it were local.
  post(body) {
    this.ctx.storage.sql.exec("INSERT INTO messages VALUES (?)", body);
  }

  async fetch(request) {
    const messages = this.ctx.storage.sql.exec("SELECT body FROM messages").toArray();
    return Response.json({ room: this.ctx.id.name, messages });
  }
}

// Requests that aren't files from your build come here.
export default {
  async fetch(request, env) {
    const room = new URL(request.url).pathname.split("/")[3] || "lobby"; // /api/rooms/NAME
    if (request.method === "POST") {
      await env.ROOMS.getByName(room).post(await request.text());
      return new Response(null, { status: 204 });
    }
    return env.ROOMS.getByName(room).fetch(request);
  },
};
```

- **Bindings.** Each name in `durableObjects` becomes a binding, such as `env.ROOMS`. Binding names use capital letters, digits, and underscores. `APP`, `VIBE_APP`, `ASSETS`, `AI`, `FILES`, and names that start with `SCALEV_` are reserved. Give each binding and secret a distinct name.
- **Objects.** `env.ROOMS.getByName(name)` returns the object for that name, and creates it the first time. `idFromName`, `newUniqueId`, `idFromString`, and `get` work too. Inside an object, `this.ctx.id.name` is its name.
- **Data.** Every object has its own SQLite database, holding up to 10 GB. Deploying, publishing, and rolling back keep it.
- **Calls.** Call an object's methods directly, like `post` above, or forward the request with `fetch`. Objects can call each other the same way.
- **Recurring tasks.** Use [managed schedules](/docs/schedule-background-jobs) for periodic work across the app. Each object keeps its own alarm for object-specific events.
- **Alarms.** `this.ctx.storage.setAlarm(time)` runs the object's `alarm()` method later, for reminders, cleanup, and retries. Each object has one alarm, so keep the next time you need and set the alarm to the earliest one.
- **WebSockets.** Answer the upgrade inside an object with `this.ctx.acceptWebSocket(socket)`, and handle `webSocketMessage(socket, message)` and `webSocketClose`. Connections stay open while the object sleeps between messages.
- **Removing a class.** If you remove a class from `durableObjects`, its objects answer HTTP 410 and keep their data. Add the class back, or roll back to a build that has it, and the data returns. Scalev retains each class and its data under the original class name.
- **Taking Production offline** stops your objects too: their alarms stop running your code, and their WebSockets close. Publishing again brings them back with their data.
- **In the Apps AI draft**, a branch can have up to 1,000 objects across all classes.

`scalev apps dev` runs your Durable Objects on your computer along with `App`, SQLite, and file storage. To start from a working example, run `scalev apps init --template durable-objects`, or follow [Build a real-time app with Durable Objects](/docs/build-a-real-time-app-with-durable-objects).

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

Your app can accept WebSocket connections on Preview and Production. Answer the upgrade request inside a Durable Object, as described in [Scale with your own Durable Objects](#scale-with-your-own-durable-objects). Each connection counts as one hosting request when it opens. On Preview, the access check covers the handshake: a page that has Preview access can connect, and a script sends the token from `scalev apps preview token` in the `X-Scalev-Preview-Access` header.

### Other rules

- **Apps run online.** Scalev blocks service worker registration, including offline PWA support.
- **Reserved paths.** Scalev uses `/.scalev/ready` to check that a deployment is ready, and `/.scalev/preview-unlock` for Preview access. Choose distinct paths for your app.
