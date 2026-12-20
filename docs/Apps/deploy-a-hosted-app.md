---
title: "Deploy and manage an app"
excerpt: "Deploy any version to Preview, publish it to Production, roll back, connect your own domain, monitor your app, and give your team access."
deprecated: false
hidden: false
metadata:
  robots: index
---

Every app has two hosted environments. **Preview** is for testing and feedback. **Production** is what your customers use. This page covers moving a version through them and running the app once it's live. To create an app and write code, see [Build an app](/docs/build-an-app).

The Apps dashboard is in Indonesian. This page shows each label as it appears, with its meaning in parentheses.

## Check schedules before deployment

[Managed jobs](/docs/schedule-background-jobs) start on deployment, including automatic Preview. Check `scalev.json` before pushing. Limit customer-facing work to Production. Running every five minutes in both environments uses 69,120 of the app's 100,000 included requests in a 30-day month. The **Schedule** tab shows projected usage, pause controls and seven days of history. Each run appears once in Monitoring and uses four hosting requests. Promotion and rollback restore the selected artifact's definitions.

## Preview and Production

| | Preview | Production |
| --- | --- | --- |
| Address | `https://preview-APP_ID.scalev.app` | `https://NAME.scalev.app`, your own domain, or both |
| Who can open it | Members with **Apps Deploy**, and anyone you share the Preview link or access code with. Your app can also require sign-in. | Your customers |
| When it changes | When you deploy a version to Preview, or on every commit with automatic Preview | Only when you publish a Preview build |

Each environment has its own SQLite data, uploaded files, and secret values. Publishing promotes the code and preserves Production's data.

While a deployment is in progress, that environment answers HTTP 503 with "Application update in progress" until the new build is ready. Publishing briefly interrupts Production in the same way.

## Share a Preview

Preview is private. Members with **Apps Deploy** get automatic access through **Buka Preview** (Open Preview) on the app page or the Preview link in Apps AI.

To let someone else in, open the app in **Apps** and choose **Bagikan Preview** (Share Preview) in the **Preview** card. Then send one of these:

- **Link Preview** (Preview link), which opens Preview right away.
- The Preview URL, with the **Kode akses** (access code) sent separately.

Viewing or resetting the access code needs the **Apps Deploy** permission.

A share link carries the access code in the `preview_code` query parameter, for example `https://preview-APP_ID.scalev.app/catalog?preview_code=CODE`. Scalev removes the parameter before loading the app. Treat the link like the code itself: anyone who has it can open Preview until you reset the code.

Each browser gets one hour of access from the moment it gets in. Refreshing the page or opening another tab keeps the original expiry. After the hour, the next page load asks for access again, and requests from a page that's already open, such as `fetch` calls, get HTTP 401. Use Production for incoming webhooks and other external server integrations. See [Preview only](/docs/build-an-app#preview-only).

To revoke access, choose **Ganti kode akses** (Reset access code) in the same dialog. Old links, codes, and CLI tokens stop working at once, and anyone using Preview has to get in again. Deploying another build keeps the current access code.

### Open Preview from the CLI

Coding agents, scripts, and test runners open Preview with the latest Scalev CLI. The CLI authenticates automatically using your Scalev login or a `SCALEV_API_KEY` with `hosted_app:deploy`. Run these in the linked app folder:

| Command | What it does |
| --- | --- |
| `scalev apps preview open [PATH]` | Opens Preview in your browser with a link that works once, within 5 minutes. Add `--json` to print `login_url` for a test runner. |
| `scalev apps preview fetch PATH` | Calls Preview and prints the response body. The HTTP status goes to standard error. Add `--method`, `--data '…'` or `--data @FILE`, `--header "Name: value"`, `--include`, `--fail`, or `--json`. |
| `scalev apps preview token` | Prints a token that opens Preview for one hour when sent in the `X-Scalev-Preview-Access` header. Add `--json` for the URL, header name, and expiry. |

```sh
scalev apps preview fetch /api/items --fail
curl --fail -H "X-Scalev-Preview-Access: $(scalev apps preview token)" "https://preview-APP_ID.scalev.app/api/items"
```

A browser test runner such as Playwright can open the `login_url` from `scalev apps preview open / --json` and then browse normally. Send the token header only on individual requests to the Preview address. A page-wide header also sends the token to every other site the page loads.

## Deploy to Preview

You can deploy to Preview from the dashboard, from Apps AI, or with the CLI. Each deployment gets a build number, such as **v7**, that the rest of the dashboard uses.

- **Latest source.** On the app page or in Apps AI, choose **Buat Preview** (Create Preview) the first time, then **Perbarui Preview** (Update Preview).
- **Any version.** Open **Riwayat** (History) → **Versi** (Versions). The list shows every commit on the default branch and every CLI upload, newest first, with its build number or **Belum di-deploy** (Awaiting first deployment). Choose **Deploy ke Preview** (Deploy to Preview) next to the version you want. Choose **Tampilkan versi sebelumnya** (Show earlier versions) to see older ones.
- **From your computer.** In a linked app directory, run `scalev apps deploy`. The CLI builds on your computer, uploads the result, and prints the Preview URL. Add `--json` to get `preview_url` and `deployment_id` in the output. `scalev apps preview` prints the URL of the current Preview build. To open or call Preview, see [Open Preview from the CLI](#open-preview-from-the-cli).

Builds from the CLI show up in **Versi** as **Upload dari CLI** (Upload from the CLI).

### Deploy to Preview automatically

Turn on **Deploy otomatis ke Preview** (Deploy to Preview automatically) on the app page. Then every new commit on the default branch deploys to Preview: Apps AI commits, pushes to the Scalev remote, and pushes to a connected GitHub repository.

- Scalev waits a few seconds, so a burst of commits deploys once, as the newest commit.
- Each commit gets a single automatic Preview build.
- For CLI uploads, run `scalev apps deploy` to update Preview.
- Production changes only when you publish.

Turning it on or off requires both **Apps Update** and **Apps Deploy**. In the API, set `auto_preview` with [Update an app](/reference/renamehostedapp).

## Publish to Production

Publishing makes Production serve the exact Preview build you select. Deploy later changes to Preview before publishing them.

- **The current Preview.** On the Production card, choose **Publish v7** (the button shows the build number).
- **An earlier build.** In **Riwayat**, choose **Publish** next to the build.
- **Build and publish in one step.** Choose **Perbarui & publish** (Update & publish), or **Buat Preview & publish** for the first build. Scalev builds the latest source, deploys it to Preview, and then publishes the same build.

With the CLI:

| Command | What it does |
| --- | --- |
| `scalev apps publish --deployment DEPLOYMENT_ID` | Publishes that Preview build. |
| `scalev apps deploy --publish` | Builds once, deploys to Preview, then publishes the same build. With `--json`, the output has `preview`, `production`, `preview_url`, and `published_url`. If publishing fails after Preview succeeds, run `scalev apps publish` with the Preview deployment ID. |

To publish only the build you reviewed, capture its deployment ID when you deploy. This example uses `jq`. Open the Preview URL it prints before you run the last line:

```sh
preview=$(scalev apps deploy --json)
printf '%s\n' "$preview" | jq -r .preview_url
deployment_id=$(printf '%s\n' "$preview" | jq -er .deployment_id)
scalev apps publish --deployment "$deployment_id"
```

Each environment stores uploaded files separately from builds. Before you publish a change that uses a file uploaded through Apps AI or the CLI, [copy the file to Production](/docs/store-app-files#add-a-file-with-apps-ai).

## Roll back or take Production offline

- **Roll back.** In **Riwayat**, choose **Rollback** next to an earlier build. With the CLI, run `scalev apps rollback --deployment DEPLOYMENT_ID`. Any ready build can be the target. Production's data and secrets stay as they are.
- **Take Production offline.** Choose **Nonaktifkan Production** (Deactivate Production), or run `scalev apps unpublish`. Production stops serving the app. Its [Durable Objects](/docs/build-an-app#scale-with-your-own-durable-objects) stop too: their alarms stop running your code, and their WebSockets close. Data stays. Preview keeps working, and you can publish again later.

## Deploy from CI

Use an API key to deploy from GitHub Actions or another CI service.

1. Create a restricted API key with `hosted_app:read` and `hosted_app:deploy`. Use a dedicated CI key. Your app's [runtime connection](/docs/use-the-scalev-api-in-apps) has its own key.
2. Store it in your CI secrets and expose it to the deploy step as `SCALEV_API_KEY`. While this variable is set, the CLI uses the key and refuses `scalev auth login`.
3. Commit `scalev.json` and your build files.

On the app page, **Deploy dengan GitHub Actions** (Deploy with GitHub Actions) shows a ready-made workflow. The core of it, using the commit SHA as the idempotency key:

```sh
npm ci
npm install --global @scalev/cli@latest
scalev apps deploy --publish --idempotency-key "$GITHUB_SHA" --json
```

If a run is interrupted, run the same command again in the same working directory with the same key. The CLI resumes the same operation.

To test Preview from CI before you publish, use the same key with `scalev apps preview fetch` or `scalev apps preview token`. See [Open Preview from the CLI](#open-preview-from-the-cli).

Connecting a GitHub repository requires removing any deploy-on-push trigger from your workflow. Use [automatic Preview](#deploy-to-preview-automatically) for new commits or start the workflow manually with `workflow_dispatch`.

## Choose the Production addresses

A published app gets a Scalev address based on the app's name when you created it, such as `print-quote.scalev.app`. The address stays the same when you rename the app.

To serve the app on your own hostname, such as `catalog.example.com`, use the **Domain** section on the app page. You need the **Apps Deploy** permission to see it.

1. Add the hostname as a domain with the **Apps** purpose. Choose **Tambah domain Apps** (Add Apps domain) here, or add it in your business's domain settings.
2. Add the DNS records Scalev shows: an ownership TXT record at `_scalev-apps.YOUR_HOSTNAME` and a CNAME to the target shown. Wait until the domain is verified and its certificate is ready.
3. Pick it in **Pilih domain Apps terverifikasi** (Choose a verified Apps domain) and choose **Hubungkan domain** (Connect domain). Use **Periksa koneksi** (Check connection) to confirm it works.

Rules for custom domains:

- One app can use one custom hostname, and a hostname can serve one app.
- Each app uses an entire hostname. To keep your store on `example.com`, give your app a dedicated subdomain such as `catalog.example.com`.
- Apps domains count toward your plan's custom domain limit. Domains that serve your Scalev store or landing pages keep serving them.
- Connect and manage domains exclusively in the dashboard.

Two switches choose which addresses serve Production: **Domain bawaan Scalev** (Scalev domain) and **Domain sendiri** (Own domain). Turning both off keeps the release published and disables public access through both addresses. When you **Disconnect** a custom domain that was switched on, the Scalev address switches back on. Preview keeps its own address.

To see the live Production URL from a linked directory, run `scalev apps health --env production --json`.

## Monitor an environment

Open the **Monitoring** tab and choose **Preview** or **Production**.

- **Ringkasan** (Overview) shows requests, the share of responses with a 5xx status, p95 time to the response headers, and median and p99 CPU time per request.
- **Log server** (Server logs) keeps the last 7 days of 5xx responses, uncaught exceptions, and `console.error` output, including errors on requests that returned HTTP 200. Logs are redacted: request paths are shortened to a pattern such as `/:param`, and console messages are replaced with a short description.
- **Live** streams every request and console message while you watch. A session lasts 3 minutes, and a new deployment ends it. Busy apps can show gaps.

Reading logs and using **Live** need the **Apps Logs Read** permission. With the CLI, log in with `scalev auth login --with-logs`, or use an API key with `hosted_app:logs:read`:

```sh
scalev apps metrics --env production --range 24h
scalev apps health --env preview
scalev apps logs --env production
scalev apps logs --env production --follow
```

In Production, the **Cache hit rate** card shows how often a lookup served a cached response. Run `scalev apps metrics --env production --range 24h --json` to see `summary.cache` and the breakdown in each time interval. The rate divides hits by all lookups (hits, stores and misses). Bypasses are counted separately. If every request bypassed the cache, the rate is null. Scalev includes the field only when it measures at least one cache decision. Cache hits count toward your hosting allowance.

`--range` accepts `1h`, `24h`, or `7d`. Filter logs with `--status 5xx`, `--severity error`, or `--q TEXT`.

If a deployment fails, choose **Detail** next to it in **Riwayat** to see the error, or run `scalev apps logs --deployment DEPLOYMENT_ID`. A deployment can be ready while its address is still unreachable, for example while a new domain's certificate is issued. `scalev apps health` checks the address itself.

## Give your team access

Grant Apps permissions in your business's role settings. For example, someone who reviews apps needs **Apps List** and **Apps Read**. Add **Apps Update** for someone who builds with Apps AI or Git, and **Apps Deploy** for someone who releases. Restricted API keys keep their assigned scopes through staff changes. OAuth needs both the granted scopes and the authorizing member's current permissions.

**Review existing keys.** Full-access business keys cover Apps operations available through API keys, including logs, secret metadata and changes to ordinary secrets. Keys with deployment access can run code that reads server bindings. Review existing keys in **Developers → API Keys** and revoke unused credentials, including keys created by former team members.

| Permission | What it allows | API scope |
| --- | --- | --- |
| **Apps List** | See the Apps menu and the app list | `hosted_app:list` |
| **Apps Read** | Open an app: details, Preview status, versions, history, health, metrics, and Git details | `hosted_app:read` |
| **Apps Create** | Create apps | `hosted_app:create` |
| **Apps Update** | Rename an app, edit with Apps AI, clone and push with Git, and upload files to Preview | `hosted_app:update` |
| **Apps Deploy** | Deploy, publish, roll back, take Production offline, retry, copy files to Production, open Preview and view or reset its access code, and manage domains | `hosted_app:deploy` |
| **Apps Delete** | Delete and restore apps in the dashboard | Dashboard only |
| **Apps Logs Read** | Read server logs and use **Live** | `hosted_app:logs:read` |
| **Apps Secrets Read** | See secret names and status | `hosted_app:secrets:read` |
| **Apps Secrets Preview Write** | Set Preview secret values | `hosted_app:secrets:preview:write` |
| **Apps Secrets Production Write** | Set Production secret values | `hosted_app:secrets:production:write` |

Request secret scopes explicitly with `scalev auth login --with-secrets`.

## Limits

| Limit | Value |
| --- | --- |
| Active apps per business | Lite 1, Basic 3, Pro 5, Ultimate 10. The **Apps** page shows your actual limit. |
| Included hosting requests | 100,000 per app per UTC calendar month across hosted Preview and Production. Additional requests use Volt. |
| CPU time per HTTP request | 1 second |
| Subrequests per HTTP request | 250. Calls to your own Durable Objects are exempt. |
| [Managed job](/docs/schedule-background-jobs) per automatic or manual run | 2 seconds of CPU time, 1,000 subrequests and 60 seconds of elapsed time. Each dispatch counts as four hosting requests. |
| Durable Object storage | 10 GB of SQLite per object |
| Durable Objects in an Apps AI draft | 1,000 per branch |
| CLI deployment | 20 MiB and 5,000 files |
| File upload through Apps AI or the CLI | 10 MiB |
| Secret value | 5 KiB |
| Server log history | 7 days |
| Live session | 3 minutes |
| Custom hostnames per app | 1 |

The app keeps serving requests above its allowance. Open **Billing** for the app's usage and daily Volt charges, including database and file usage. See [Apps hosting and Volt](/docs/apps-hosting-billing) for all five allowances and how to restore access if a negative balance leads to suspension.

## If you switch to a lower paid plan

Your existing apps stay available and published apps stay online. The dashboard and CLI share the same app limit. For example, if you have three apps and switch to Lite, you can keep editing all three. To create another app, you need an available slot. Only active apps count toward the limit.

## If you move to Free

Apps becomes read-only on Free.

- Every published app is taken out of Production. Preview keeps serving its last build, and members with **Apps Deploy** can still open it and view or reset its access code.
- Builds that were waiting fail, and automatic Preview stops.
- You can still open apps and read logs, metrics, and secret names. You can also take Production offline, move apps to Sampah, delete secrets, remove domains, and disconnect GitHub.

Creating, editing, deploying, publishing, and uploading return `403 apps_not_allowed` until you upgrade. After upgrading, publish each app when you're ready.

## Delete or restore an app

In **Apps**, open the app and go to **Settings → Hapus app**. Take Production offline first and wait for any active deployment or Apps AI request to finish. Choose **Lanjut ke verifikasi**, then enter the code from your account email or authenticator app and choose **Pindahkan ke Sampah**.

The app leaves the active list and frees its slot immediately. Preview and scheduled tasks stop. Your code, secrets, files, databases, and release history stay available for recovery for **24 hours**. **Sampah** can hold any number of apps.

To undo deletion, choose **Sampah** in the **Apps** toolbar and choose **Pulihkan** before the displayed deadline. You need an eligible plan and a free active app slot. If all slots are in use, move another app to **Sampah** first. Restoring brings back the existing Preview. Publish Production separately.

After the deadline, recovery closes and Scalev permanently removes app data from its active systems. Cleanup retries if a provider is unavailable. This includes the Scalev Git remote, Apps AI conversations, deployments, secrets, and both environments' databases and uploaded files. Your GitHub repository, local clones, domain registration, and independent billing records remain. Provider logs and backups follow their retention periods.

Use the dashboard with the **Apps Delete** permission to delete or restore an app.

To integrate with Apps directly, start with [List apps](/reference/listhostedapps) in the API reference.
