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

## Choose a stack

For a new interactive app, start with **React, TypeScript, and Vite**. Vite builds the frontend into files that Scalev can serve directly. For a single page with a form or calculator, plain HTML, CSS, and a little JavaScript are enough. Choose the CLI starter that fits what the app needs.

| What you’re building | Starter | How it runs |
| --- | --- | --- |
| A quote calculator, public catalog, or dashboard that reads public data | `scalev init --template static` | The browser runs the frontend. The starter includes Vite. Add React and TypeScript if you need components and shared UI state. |
| A booking tool that saves reservations, a blog with an editorial CMS, or an app that calls an API with a private key | `scalev init --template sqlite` | Use the same frontend and handle requests in a JavaScript or TypeScript Cloudflare Worker. Store shared records in SQLite and keep credentials in Apps Secrets. |

The SQLite starter exports a class named `App` that extends `DurableObject`. Implement its `fetch(request)` method for your API routes, such as `/api/reservations`. Inside that class, use `this.ctx.storage.sql` for queries and `this.env.KEY_NAME` for a configured secret. For example, a CMS can call an external editorial service from an authenticated handler without sending the key to the browser.

**Bringing an existing framework?** Keep it if its build produces browser-ready HTML, CSS, and JavaScript. React, Vue, Svelte, and Angular frontend builds fit this model, as do static exports from Next.js, Nuxt, and Astro. Point `assets` in `scalev.json` at the actual output directory, such as `dist` or `out`.

Features that run on every request, such as server-side rendering or a server action, need a compatible Worker handler or a separately hosted backend. The same applies to a conventional Express server, Django, Laravel, or Rails. Node.js runs the CLI and your build on your computer or CI runner. Scalev runs your deployed server code in a Worker.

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
