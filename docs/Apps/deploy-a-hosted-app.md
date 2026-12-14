---
title: "Deploy and manage an app"
excerpt: "Deploy any version to Preview, publish it to Production, roll back, connect your own domain, monitor your app, and give your team access."
deprecated: false
hidden: false
metadata:
  robots: index
---

Every project has two hosted environments. **Preview** is for testing and feedback. **Production** is what your customers use. This page covers moving a version through them and running the app once it's live. To create a project and write code, see [Build an app](/docs/build-an-app).

The Apps dashboard is in Indonesian. This page shows each label as it appears, with its meaning in parentheses.

## Check schedules before deployment

[Managed jobs](/docs/schedule-background-jobs) start on deployment, including automatic Preview. Check `scalev.json` before pushing. Limit customer-facing work to Production. Running every five minutes on both environments uses 69,120 shared requests in 30 days and may block visitors. The **Schedule** tab shows projected usage, pause controls and seven days of history. Each run appears once in Monitoring and uses four hosting requests. Promotion and rollback restore the selected artifact's definitions.

## Preview and Production

| | Preview | Production |
| --- | --- | --- |
| Address | `https://preview-PROJECT_ID.scalev.app` | `https://NAME.scalev.app`, your own domain, or both |
| Who can open it | Members with **Apps Deploy**, and anyone you share the Preview link or access code with. Your app can also require sign-in. | Your customers |
| When it changes | When you deploy a version to Preview, or on every commit with automatic Preview | Only when you publish a Preview build |

Each environment has its own SQLite data, uploaded files, and secret values. Publishing copies code, not data: Production keeps its own data when you publish a new build.

While a deployment is in progress, that environment answers HTTP 503 with "Application update in progress" until the new build is ready. Publishing briefly interrupts Production in the same way.

## Share a Preview

Preview is private. Members with the **Apps Deploy** permission open it with **Buka Preview** (Open Preview) on the project page or the Preview link in Apps AI, without typing anything.

To let someone else in, open the project in **Apps** and choose **Bagikan Preview** (Share Preview) in the **Preview** card. Then send one of these:

- **Link Preview** (Preview link), which opens Preview right away.
- The Preview URL, with the **Kode akses** (access code) sent separately.

Viewing or resetting the access code needs the **Apps Deploy** permission.

A share link carries the access code in the `preview_code` query parameter, for example `https://preview-PROJECT_ID.scalev.app/catalog?preview_code=CODE`. Scalev removes the parameter before loading the app. Treat the link like the code itself: anyone who has it can open Preview until you reset the code.

Each browser gets one hour of access from the moment it gets in. Refreshing the page or opening another tab keeps the original expiry. After the hour, the next page load asks for access again, and requests from a page that's already open, such as `fetch` calls, get HTTP 401. Webhooks and other requests from outside servers can't reach Preview. See [Preview only](/docs/build-an-app#preview-only).

To revoke access, choose **Ganti kode akses** (Reset access code) in the same dialog. Old links, codes, and CLI tokens stop working at once, and anyone using Preview has to get in again. Deploying another build keeps the current access code.

### Open Preview from the CLI

Coding agents, scripts, and test runners open Preview with CLI 0.7.0 or later. The CLI uses your Scalev login, or a `SCALEV_API_KEY` with `hosted_app:deploy`, so it never needs the access code. Run these in the linked project folder:

| Command | What it does |
| --- | --- |
| `scalev preview open [PATH]` | Opens Preview in your browser with a link that works once, within 5 minutes. With `--json`, it prints `login_url` instead of opening a browser. |
| `scalev preview fetch PATH` | Calls Preview and prints the response body. The HTTP status goes to standard error. Add `--method`, `--data '…'` or `--data @FILE`, `--header "Name: value"`, `--include`, `--fail`, or `--json`. |
| `scalev preview token` | Prints a token that opens Preview for one hour when sent in the `X-Scalev-Preview-Access` header. Add `--json` for the URL, header name, and expiry. |

```sh
scalev preview fetch /api/items --fail
curl --fail -H "X-Scalev-Preview-Access: $(scalev preview token)" "https://preview-PROJECT_ID.scalev.app/api/items"
```

A browser test runner such as Playwright can open the `login_url` from `scalev preview open / --json` and then browse normally. Send the token header only to the Preview address. Don't set it as a page-wide browser header, because the browser would send it to every other site the page loads.

## Deploy to Preview

You can deploy to Preview from the dashboard, from Apps AI, or with the CLI. Each deployment gets a build number, such as **v7**, that the rest of the dashboard uses.

- **Latest source.** On the project page or in Apps AI, choose **Buat Preview** (Create Preview) the first time, then **Perbarui Preview** (Update Preview).
- **Any version.** Open **Riwayat** (History) → **Versi** (Versions). The list shows every commit on the default branch and every CLI upload, newest first, with its build number or **Belum di-deploy** (Never deployed). Choose **Deploy ke Preview** (Deploy to Preview) next to the version you want. Choose **Tampilkan versi sebelumnya** (Show earlier versions) to see older ones.
- **From your computer.** In a linked project directory, run `scalev deploy`. The CLI builds on your computer, uploads the result, and prints the Preview URL. Add `--json` to get `preview_url` and `deployment_id` in the output. `scalev preview` prints the Preview URL without deploying. To open or call Preview, see [Open Preview from the CLI](#open-preview-from-the-cli).

Builds from the CLI show up in **Versi** as **Upload dari CLI** (Upload from the CLI).

### Deploy to Preview automatically

Turn on **Deploy otomatis ke Preview** (Deploy to Preview automatically) on the project page. Then every new commit on the default branch deploys to Preview: Apps AI commits, pushes to the Scalev remote, and pushes to a connected GitHub repository.

- Scalev waits a few seconds, so a burst of commits deploys once, as the newest commit.
- Commits that already have a Preview build aren't deployed again.
- CLI uploads don't trigger it. Use `scalev deploy` for those.
- Production never changes automatically.

Turning it on or off requires both **Apps Update** and **Apps Deploy**. In the API, set `auto_preview` with [Update an Apps project](/reference/renamehostedapp).

## Publish to Production

Publishing makes Production serve one exact Preview build. Changes made after that build aren't included.

- **The current Preview.** On the Production card, choose **Publish v7** (the button shows the build number).
- **An earlier build.** In **Riwayat**, choose **Publish** next to the build.
- **Build and publish in one step.** Choose **Perbarui & publish** (Update & publish), or **Buat Preview & publish** for the first build. Scalev builds the latest source, deploys it to Preview, and then publishes the same build.

With the CLI:

| Command | What it does |
| --- | --- |
| `scalev publish --deployment DEPLOYMENT_ID` | Publishes that Preview build. |
| `scalev deploy --publish` | Builds once, deploys to Preview, then publishes the same build. With `--json`, the output has `preview`, `production`, `preview_url`, and `published_url`. If publishing fails after Preview succeeds, run `scalev publish` with the Preview deployment ID. |

To publish only the build you reviewed, capture its deployment ID when you deploy. This example uses `jq`. Open the Preview URL it prints before you run the last line:

```sh
preview=$(scalev deploy --json)
printf '%s\n' "$preview" | jq -r .preview_url
deployment_id=$(printf '%s\n' "$preview" | jq -er .deployment_id)
scalev publish --deployment "$deployment_id"
```

Uploaded files live in storage, not in the build. Before you publish a change that uses a file uploaded through Apps AI or the CLI, [copy the file to Production](/docs/store-app-files#add-a-file-with-apps-ai).

## Roll back or take Production offline

- **Roll back.** In **Riwayat**, choose **Rollback** next to an earlier build. With the CLI, run `scalev rollback --deployment DEPLOYMENT_ID`. Any ready build can be the target. Production's data and secrets stay as they are.
- **Take Production offline.** Choose **Nonaktifkan Production** (Deactivate Production), or run `scalev unpublish`. Production stops serving the app. Its [Durable Objects](/docs/build-an-app#scale-with-your-own-durable-objects) stop too: their alarms stop running your code, and their WebSockets close. Data stays. Preview keeps working, and you can publish again later.

## Deploy from CI

You can deploy from GitHub Actions or another CI service with an API key instead of a browser login.

1. As the business owner, create a restricted API key with `hosted_app:read` and `hosted_app:deploy`. Keys created by other members can't use Apps.
2. Store it in your CI secrets and expose it to the deploy step as `SCALEV_API_KEY`. While this variable is set, the CLI uses the key and refuses `scalev login`.
3. Commit `scalev.json` and your build files.

On the project page, **Deploy dengan GitHub Actions** (Deploy with GitHub Actions) shows a ready-made workflow. The core of it, using the commit SHA as the idempotency key:

```sh
npm ci
npm install --global @scalev/cli@0.5.0
scalev deploy --publish --idempotency-key "$GITHUB_SHA" --json
```

Pin the CLI version you tested. If a run is interrupted, run the same command again in the same working directory with the same key. The CLI resumes the operation instead of starting a new one.

To test Preview from CI before you publish, use the same key with `scalev preview fetch` or `scalev preview token`. See [Open Preview from the CLI](#open-preview-from-the-cli).

If you connect a GitHub repository to the project, Scalev doesn't allow a workflow that deploys on every push. Use [automatic Preview](#deploy-to-preview-automatically) instead, or run the workflow manually with `workflow_dispatch`.

## Choose the Production addresses

A published app gets a Scalev address based on the project's name when you created it, such as `print-quote.scalev.app`. Renaming the project doesn't change it.

To serve the app on your own hostname, such as `catalog.example.com`, use the **Domain** section on the project page. You need the **Apps Deploy** permission to see it.

1. Add the hostname as a domain with the **Apps** purpose. Choose **Tambah domain Apps** (Add Apps domain) here, or add it in your business's domain settings.
2. Add the DNS records Scalev shows: an ownership TXT record at `_scalev-apps.YOUR_HOSTNAME` and a CNAME to the target shown. Wait until the domain is verified and its certificate is ready.
3. Pick it in **Pilih domain Apps terverifikasi** (Choose a verified Apps domain) and choose **Hubungkan domain** (Connect domain). Use **Periksa koneksi** (Check connection) to confirm it works.

Rules for custom domains:

- One app can use one custom hostname, and a hostname can serve one app.
- An app uses the whole hostname. You can't connect a path such as `example.com/catalog`.
- Apps domains count toward your plan's custom domain limit. Domains that serve your Scalev store or landing pages keep serving them.
- You manage domains in the dashboard. The CLI and API don't connect domains.

Two switches choose which addresses serve Production: **Domain bawaan Scalev** (Scalev domain) and **Domain sendiri** (Own domain). If you turn both off, the app stays published but has no public address. When you **Disconnect** a custom domain that was switched on, the Scalev address switches back on. None of this changes the Preview address.

To see the live Production URL from a linked directory, run `scalev health --env production --json`.

## Monitor an environment

Open the **Monitoring** tab and choose **Preview** or **Production**.

- **Ringkasan** (Overview) shows requests, the share of responses with a 5xx status, p95 time to the response headers, and median and p99 CPU time per request.
- **Log server** (Server logs) keeps the last 7 days of 5xx responses, uncaught exceptions, and `console.error` output, including errors on requests that returned HTTP 200. Logs are redacted: request paths are shortened to a pattern such as `/:param`, and console messages are replaced with a short description.
- **Live** streams every request and console message while you watch. A session lasts 3 minutes, and a new deployment ends it. Busy apps can show gaps.

Reading logs and using **Live** need the **Apps Logs Read** permission. With the CLI, log in with `scalev login --with-logs --business BUSINESS_ID`, or use an API key with `hosted_app:logs:read`:

```sh
scalev metrics --env production --range 24h
scalev health --env preview
scalev logs --env production
scalev logs --env production --follow
```

In Production, the **Cache hit rate** card shows how often a lookup served a cached response. Run `scalev metrics --env production --range 24h --json` to see `summary.cache` and the breakdown in each time interval. The rate divides hits by all lookups (hits, stores and misses). Bypasses are counted separately. If every request bypassed the cache, the rate is null. When there are no measured cache decisions, the field is absent. Cache hits count toward your hosting allowance.

`--range` accepts `1h`, `24h`, or `7d`. Filter logs with `--status 5xx`, `--severity error`, or `--q TEXT`.

If a deployment fails, choose **Detail** next to it in **Riwayat** to see the error, or run `scalev logs --deployment DEPLOYMENT_ID`. A deployment can be ready while its address is still unreachable, for example while a new domain's certificate is issued. `scalev health` checks the address itself.

## Give your team access

Grant Apps permissions in your business's role settings. For example, someone who reviews projects needs **Apps List** and **Apps Read**. Add **Apps Update** for someone who builds with Apps AI or Git, and **Apps Deploy** for someone who releases. Restricted API keys and OAuth apps use the matching scopes.

| Permission | What it allows | API scope |
| --- | --- | --- |
| **Apps List** | See the Apps menu and the project list | `hosted_app:list` |
| **Apps Read** | Open a project: details, Preview status, versions, history, health, metrics, and Git details | `hosted_app:read` |
| **Apps Create** | Create projects | `hosted_app:create` |
| **Apps Update** | Rename a project, edit with Apps AI, clone and push with Git, and upload files to Preview | `hosted_app:update` |
| **Apps Deploy** | Deploy, publish, roll back, take Production offline, retry, copy files to Production, open Preview and view or reset its access code, and manage domains | `hosted_app:deploy` |
| **Apps Delete** | Delete and restore projects in the dashboard | Dashboard only |
| **Apps Logs Read** | Read server logs and use **Live** | `hosted_app:logs:read` |
| **Apps Secrets Read** | See secret names and status | `hosted_app:secrets:read` |
| **Apps Secrets Preview Write** | Set Preview secret values | `hosted_app:secrets:preview:write` |
| **Apps Secrets Production Write** | Set Production secret values | `hosted_app:secrets:production:write` |

Apps accepts API keys and OAuth tokens only when the business owner issued them. The default OAuth consent doesn't include the secret scopes.

## Limits

| Limit | Value |
| --- | --- |
| Projects per business during the pilot | 3 active projects. Projects in Sampah do not count |
| Hosting requests | 100,000 per business per calendar month (UTC), across Preview and Production of all its apps. Every request counts, including static files. A WebSocket counts once, when it connects. Scalev's own health checks don't. |
| CPU time per request | 50 ms |
| Subrequests per request | 50. Calls to your own Durable Objects don't count. |
| Durable Object storage | 10 GB of SQLite per object |
| Durable Objects in an Apps AI draft | 1,000 per branch |
| CLI deployment | 20 MiB and 5,000 files |
| File upload through Apps AI or the CLI | 10 MiB |
| Secret value | 5 KiB |
| Server log history | 7 days |
| Live session | 3 minutes |
| Custom hostnames per app | 1 |

When a business uses up its hosting requests, its apps answer HTTP 429 until the next month starts. Scalev updates the count every few minutes, so blocking can start a few minutes late.

## If your plan drops below Basic

Apps needs a Basic, Pro, or Ultimate plan. If your business moves to Free or Lite, Apps becomes read-only:

- Every published app is taken out of Production. Preview keeps serving its last build, and members with **Apps Deploy** can still open it and view or reset its access code.
- Builds that were waiting fail, and automatic Preview stops.
- You can still open projects and read logs, metrics, and secret names. You can also take Production offline, move projects to Sampah, delete secrets, remove domains, and disconnect GitHub.

Creating, editing, deploying, publishing, and uploading return `403 apps_not_allowed` until you upgrade. Upgrading doesn't publish your apps again automatically. Publish them when you're ready.

## Delete or restore a project

In **Apps**, open the project and go to **Settings → Hapus project**. Take Production offline first and wait for any active deployment or Apps AI request to finish. Choose **Lanjut ke verifikasi**, then enter the code from your account email or authenticator app and choose **Pindahkan ke Sampah**.

The project leaves the active list and frees its slot immediately. Preview and scheduled tasks stop. Your code, secrets, files, databases, and release history stay available for recovery for **24 hours**. There is no limit on the number of projects in **Sampah**.

To undo deletion, open **Apps → Sampah** and choose **Pulihkan** before the displayed deadline. You need an eligible plan and a free active project slot. If all three slots are in use, move another project to **Sampah** first. Restoring brings back the existing Preview. Publish Production separately.

After the deadline, recovery closes and Scalev permanently removes project data from its active systems. Cleanup retries if a provider is unavailable. This includes the Scalev Git remote, Apps AI conversations, deployments, secrets, and both environments' databases and uploaded files. Your GitHub repository, local clones, domain registration, and independent billing records remain. Provider logs and backups follow their retention periods.

Deletion and recovery require **Apps Delete** in the dashboard. API keys, the CLI, and MCP cannot perform them.

To integrate with Apps directly, start with [List Apps projects](/reference/listhostedapps) in the API reference.
