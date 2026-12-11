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

## Preview and Production

| | Preview | Production |
| --- | --- | --- |
| Address | `https://preview-PROJECT_ID.scalev.app` | `https://NAME.scalev.app`, your own domain, or both |
| Who can open it | Anyone with the link and the Preview password. Your app can also require sign-in. | Your customers |
| When it changes | When you deploy a version to Preview, or on every commit with automatic Preview | Only when you publish a Preview build |

Each environment has its own SQLite data, uploaded files, and secret values. Publishing copies code, not data: Production keeps its own data when you publish a new build.

While a deployment is in progress, that environment answers HTTP 503 with "Application update in progress" until the new build is ready. Publishing briefly interrupts Production in the same way.

## Share a Preview

Preview asks for a password before it loads. To share it, open the project in **Apps** and choose **Bagikan Preview** (Share Preview) in the **Preview** card. Then send one of these:

- **Link dengan password** (Link with password), which opens Preview without the prompt.
- The Preview URL, with the **Password** sent separately.

Viewing or resetting the password needs the **Apps Deploy** permission. Members who have it skip the prompt when they choose **Buka Preview** (Open Preview) on the project page or the Preview link in Apps AI. The CLI prints the Preview URL. Get the password from the dashboard.

A share link carries the password in the `preview_password` query parameter, for example `https://preview-PROJECT_ID.scalev.app/catalog?preview_password=PASSWORD`. Scalev removes the parameter before loading the app. Treat the link like the password itself: anyone who has it can open Preview until you reset the password.

Each browser gets one hour of access from the moment the password is entered. Refreshing the page or opening another tab keeps the original expiry. After the hour, the next page load asks for the password again, and requests from a page that's already open, such as `fetch` calls, get HTTP 401. Webhooks and other requests from outside servers can't reach Preview. See [Preview only](/docs/build-an-app#preview-only).

To revoke access, choose **Ganti password** (Reset password) in the same dialog. Old links and passwords stop working at once, and anyone using Preview has to enter the new password. Deploying another build keeps the current password.

## Deploy to Preview

You can deploy to Preview from the dashboard, from Apps AI, or with the CLI. Each deployment gets a build number, such as **v7**, that the rest of the dashboard uses.

- **Latest source.** On the project page or in Apps AI, choose **Buat Preview** (Create Preview) the first time, then **Perbarui Preview** (Update Preview).
- **Any version.** Open **Riwayat** (History) → **Versi** (Versions). The list shows every commit on the default branch and every CLI upload, newest first, with its build number or **Belum di-deploy** (Never deployed). Choose **Deploy ke Preview** (Deploy to Preview) next to the version you want. Choose **Tampilkan versi sebelumnya** (Show earlier versions) to see older ones.
- **From your computer.** In a linked project directory, run `scalev deploy`. The CLI builds on your computer, uploads the result, and prints the Preview URL. Add `--json` to get `preview_url` and `deployment_id` in the output. `scalev preview` prints the Preview URL without deploying.

Builds from the CLI show up in **Versi** as **Upload dari CLI** (Upload from the CLI).

### Deploy to Preview automatically

Turn on **Deploy otomatis ke Preview** (Deploy to Preview automatically) on the project page. Then every new commit on the default branch deploys to Preview: Apps AI commits, pushes to the Scalev remote, and pushes to a connected GitHub repository.

- Scalev waits a few seconds, so a burst of commits deploys once, as the newest commit.
- Commits that already have a Preview build aren't deployed again.
- CLI uploads don't trigger it. Use `scalev deploy` for those.
- Production never changes automatically.

Turning it on needs the **Apps Deploy** permission. In the API, set `auto_preview` with [Update an Apps project](/reference/renamehostedapp).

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
- **Take Production offline.** Choose **Nonaktifkan Production** (Deactivate Production), or run `scalev unpublish`. Production stops serving the app. Preview keeps working, and you can publish again later.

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
| **Apps Deploy** | Deploy, publish, roll back, take Production offline, retry, copy files to Production, turn on automatic Preview, view and reset the Preview password, and manage domains | `hosted_app:deploy` |
| **Apps Delete** | Archive projects | `hosted_app:delete` |
| **Apps Logs Read** | Read server logs and use **Live** | `hosted_app:logs:read` |
| **Apps Secrets Read** | See secret names and status | `hosted_app:secrets:read` |
| **Apps Secrets Preview Write** | Set Preview secret values | `hosted_app:secrets:preview:write` |
| **Apps Secrets Production Write** | Set Production secret values | `hosted_app:secrets:production:write` |

Apps accepts API keys and OAuth tokens only when the business owner issued them. The default OAuth consent doesn't include the secret scopes.

## Limits

| Limit | Value |
| --- | --- |
| Projects per business during the pilot | 3, not counting archived projects |
| Hosting requests | 100,000 per business per calendar month (UTC), across Preview and Production of all its apps. Every request counts, including static files. Scalev's own health checks don't. |
| CPU time per request | 50 ms |
| Subrequests per request | 50 |
| CLI deployment | 20 MiB and 5,000 files |
| File upload through Apps AI or the CLI | 10 MiB |
| Secret value | 5 KiB |
| Server log history | 7 days |
| Live session | 3 minutes |
| Custom hostnames per app | 1 |

When a business uses up its hosting requests, its apps answer HTTP 429 until the next month starts. Scalev updates the count every few minutes, so blocking can start a few minutes late.

## If your plan drops below Basic

Apps needs a Basic, Pro, or Ultimate plan. If your business moves to Free or Lite, Apps becomes read-only:

- Every published app is taken out of Production. Preview keeps serving its last build, and members with **Apps Deploy** can still view and reset its password.
- Builds that were waiting fail, and automatic Preview stops.
- You can still open projects and read logs, metrics, and secret names. You can also take Production offline, archive projects, delete secrets, remove domains, and disconnect GitHub.

Creating, editing, deploying, publishing, and uploading return `403 apps_not_allowed` until you upgrade. Upgrading doesn't publish your apps again automatically. Publish them when you're ready.

## Archive a project

Choose **Arsipkan project** (Archive project) on the project page. Take Production offline first, and wait for any deployment in progress to finish. Archiving takes Preview down, deletes the project's secrets, and frees a project slot. It needs the **Apps Delete** permission.

To integrate with Apps directly, start with [List Apps projects](/reference/listhostedapps) in the API reference.
