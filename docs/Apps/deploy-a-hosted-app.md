---
title: "Deploy and manage an app"
excerpt: "Create a project, share a Preview, publish a specific version, and manage Production addresses and logs."
deprecated: false
hidden: false
metadata:
  robots: index
---

Open **Apps** in a business that has Apps enabled. Your role needs permission to list projects to see the menu and permission to read a project to open its details. Choose the AI editor to build in the dashboard, or **Bring your own code** to deploy from your computer. Both project types have a hosted Preview and a separate Production environment. The pilot allows three active projects per business.

To give a teammate access, grant the relevant Apps permissions in the business’s role settings. For example, grant **List** and **Read** to someone who reviews projects. Add **Update** for someone who edits drafts, or **Deploy** for someone who publishes releases. Creating projects, archiving them, reading server logs and managing secrets each have their own permissions.

## Supported languages and frameworks

Scalev Apps hosts static websites, browser apps, and web apps with a server-side API. The frontend build produces files served to the browser. Server code runs in a Cloudflare Worker. Node.js 22 or later runs the CLI and build tools locally or in CI.

| Stack | Hosting support | Requirements |
| --- | --- | --- |
| HTML, CSS, and JavaScript | Supported | Serve the files directly. TypeScript is supported when your build compiles it to browser JavaScript. |
| React, Vue, Svelte, Angular | Supported for client-side builds | Build the frontend into static files. Set `assets` in `scalev.json` to the output directory. Vite is one compatible build tool. |
| Next.js, Nuxt, Astro | Supported for static exports | Export or prerender the site at build time. Features that need a server on each request, such as SSR or server actions, require a Worker implementation or a separate backend. |
| JavaScript or TypeScript backend | Supported on Cloudflare Workers | Set `worker` in `scalev.json` to an entry file that exports a Durable Object class named `App`. Its `fetch(request)` method handles API requests. Server dependencies must run in the Workers runtime. |
| Conventional Node.js servers such as Express, Python/Django, PHP/Laravel, and Ruby on Rails | Unsupported as server deployments on Scalev Apps | Host the existing backend separately and call it from the frontend, or port its request handlers to a Scalev Worker. |

For example, a calculator can run entirely in the browser. A booking tool or editorial CMS can store shared records in SQLite through `this.ctx.storage.sql` inside `App`. The same handler can call an external HTTPS API using an Apps Secret such as `this.env.KEY_NAME`.

The CLI includes two starters. Initialize one in a new folder.

```sh
# Static site or browser app
scalev init --template static

# Frontend and Worker API with persistent SQLite
scalev init --template sqlite
```

## Start in the editor or CLI

In the AI editor, describe the app and test the private draft. Saving a change or finishing an AI generation keeps it in the editor. Choose **Create Preview** or **Update Preview** when you want to share it. AI generation uses Volt. Hosting requests use the business's hosting allowance.

For a CLI project, install Node.js 22 or later and get the business ID and project ID from the project's setup panel. To start a static app in a new directory, run the following commands with your own IDs.

```sh
npm install -g @scalev/cli
scalev login --business BUSINESS_ID
mkdir my-app
cd my-app
scalev init --template static
npm install
scalev link --project PROJECT_ID
scalev dev
```

To create a project from an initialized directory, run `scalev link --name "Editorial CMS"` in place of the link command above. For an existing codebase, define your build command and asset directory in `scalev.json`. The CLI builds on your computer and uploads a verified archive of up to 20 MiB.

## Share a Preview and publish a release

| Action | What visitors see |
|---|---|
| `scalev deploy` or **Update Preview** | The new build at the project's stable `https://preview-<project-id>.scalev.app` address. Anyone with the link can open it unless your app implements its own access checks. Production keeps serving its current release. |
| `scalev publish --deployment PREVIEW_DEPLOYMENT_ID` or **Publish Preview** | Production serves that exact Preview build, even if you have since edited the draft. Get the deployment ID from `scalev deploy --json` or the project's deployment history. |
| `scalev deploy --publish` or **Update Preview & Publish** | Scalev builds once, updates Preview, then publishes the same artifact. If publishing fails after Preview succeeds, retry just the publish command with the successful Preview deployment ID. |
| `scalev rollback --deployment PREVIOUS_DEPLOYMENT_ID` | Production serves the selected earlier build. Its stored data and current secrets stay in place. |
| `scalev unpublish` | Production stops serving the app. The hosted Preview remains available. |

Each hosted environment has its own SQLite data and secret values. Publishing promotes code. It does not copy Preview data into Production. The business shares a monthly pilot allowance of 100,000 hosting requests across its apps. Public URL health checks are exempt.

For example, this shell workflow uses `jq` to capture the exact deployment you reviewed. Open the URL printed by the second command before running the publish command.

```sh
preview=$(scalev deploy --json)
printf '%s\n' "$preview" | jq -r .preview_url
deployment_id=$(printf '%s\n' "$preview" | jq -er .deployment_id)
scalev publish --deployment "$deployment_id"
```

## Deploy from CI

Commit the linked `scalev.json` and your build files. Supply a restricted `SCALEV_API_KEY` with `hosted_app:read` and `hosted_app:deploy` to the deployment step through your CI credential store. With this variable set, the CLI authenticates without a browser login.

For example, a GitHub Actions job on a trusted branch can use the commit SHA as the operation's idempotency key. Rerun the same command in the same working directory with the same key to resume an interrupted operation.

```sh
npm ci
npm install --global @scalev/cli@0.3.1
scalev deploy --publish --idempotency-key "$GITHUB_SHA" --json
```

## Choose the Production addresses

A published app starts with a Scalev address such as `my-catalog.scalev.app`. You keep the address when you rename the project. To serve the same release on your own hostname, open the project's **Domain** settings. Select a verified **Apps** domain, or add one there and follow the DNS instructions, including the ownership TXT record and the displayed CNAME target. Wait for verification and certificate setup before connecting it.

One app can connect one custom hostname. For example, use `catalog.example.com` if `example.com` already serves a storefront. An Apps connection uses the entire hostname. A path such as `example.com/catalog` cannot be connected independently. The selector shows eligible Apps domains, and your Commerce domains continue serving their existing sites.

You can enable the Scalev address, the custom address, both, or neither. Turning both off keeps the release published with no public Production address. Disconnecting an **enabled** custom domain restores the Scalev address. Disconnecting an already disabled custom domain preserves the Scalev address switch. None of these settings changes the Preview address.

Manage domain connections in the dashboard. From the linked CLI directory, you can inspect the resulting public Production URL with `scalev health --env production --json`.

## Monitor an environment

In **Monitoring**, select **Preview** or **Production**. **Overview** shows request volume, the fraction of HTTP responses with a 5xx status, p95 response time, and median and p99 Worker CPU time. Inspect public URL health separately from deployment status. A ready deployment can still have an unreachable domain.

```sh
scalev metrics --env production --range 24h
scalev health --env preview
scalev logs --env production
scalev logs --env production --follow
```

**Server logs** retains redacted 5xx responses, exceptions and explicit console errors, including errors on requests that returned HTTP 200. **Live** streams new requests across all statuses and console levels while connected. Sampling or disconnects can leave gaps. To read request details or console output, use `scalev login --with-logs --business BUSINESS_ID` or a restricted key with `hosted_app:logs:read`. For a failed deployment, use `scalev logs --deployment DEPLOYMENT_ID`.

For write-only credentials and an authenticated server-side CMS example, see [Use server-side secrets in an app](/docs/hosted-app-secrets). To integrate directly with Scalev, start with [List Apps projects](/reference/listhostedapps).
