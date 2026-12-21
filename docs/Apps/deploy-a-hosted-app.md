---
title: "Deploy and roll back"
excerpt: "Test a build in Preview, publish that exact version and recover from a bad release. Publishing promotes code. Production keeps its own data and secrets."
deprecated: false
hidden: false
metadata:
  robots: index
---

Deploy a build to Preview, test it privately and choose when customers see it. If you are starting from scratch, [build your first app](/docs/build-an-app).

## Preview and Production

| | Preview | Production |
| --- | --- | --- |
| Address | `https://preview-APP_ID.scalev.app` | `https://NAME.scalev.app`, your own domain, or both |
| Who can open it | Members with **Apps Deploy**, and anyone you share the Preview link or access code with. Your app can also require sign-in. | Your customers |
| When it changes | When you deploy a version to Preview, or on every commit with automatic Preview | Only when you publish a Preview build |

Each environment has its own SQLite data, uploaded files, and secret values. Publishing promotes the code and preserves Production's data.

While a deployment is in progress, that environment answers HTTP 503 with "Application update in progress" until the new build is ready. Publishing briefly interrupts Production in the same way.

## Check schedules before deployment

[Scheduled jobs](/docs/schedule-background-jobs) can start on deployment, including automatic Preview. Check `scalev.json`, restrict customer-facing jobs to Production and [estimate the cost](/docs/apps-hosting-billing#estimate-a-scheduled-job). Publishing and rolling back restore the schedules in the chosen build.

A [managed business API connection](/docs/use-the-scalev-api-in-apps) can reach **live business data** from Preview. Test reads first and use test credentials for other services.

## Deploy to Preview

You can deploy to Preview from the dashboard, from Apps AI, or with the CLI. Each deployment gets a build number, such as **v7**, that the rest of the dashboard uses.

- **Latest source.** On the app page or in Apps AI, choose **Buat Preview** (Create Preview) the first time, then **Perbarui Preview** (Update Preview).
- **A specific commit.** On the **App** tab, open **Riwayat** (History) → **Versi** (Versions). Choose **Deploy ke Preview** (Deploy to Preview) for a commit that has no build yet or whose build failed. For a ready build, you can [publish or roll back](#publish-to-production) directly. Choose **Tampilkan versi sebelumnya** (Show earlier versions) for older entries.
- **From your computer.** In a linked app directory, run `scalev apps deploy`. The CLI builds on your computer, uploads the result, and prints the Preview URL. Add `--json` to get `preview_url` and `deployment_id` in the output. `scalev apps preview` prints the URL of the current Preview build. To open or call Preview, see [Open Preview from the CLI](#open-preview-from-the-cli).

Builds from the CLI show up in **Versi** as **Upload dari CLI** (Upload from the CLI).

## Share a Preview

Preview is private. Members with **Apps Deploy** get automatic access through **Buka Preview** (Open Preview) on the app page or the Preview link in Apps AI.

To let someone else in, open the app in **Apps** and choose **Bagikan Preview** (Share Preview) in the **Preview** card. Then send one of these:

- **Link Preview** (Preview link), which opens Preview right away.
- The Preview URL, with the **Kode akses** (access code) sent separately.

Viewing or resetting the access code needs the **Apps Deploy** permission.

A share link carries the access code in the `preview_code` query parameter, for example `https://preview-APP_ID.scalev.app/catalog?preview_code=CODE`. Scalev removes the parameter before loading the app. Treat the link like the code itself: anyone who has it can open Preview until you reset the code.

Each browser gets one hour of access from the moment it gets in. Refreshing the page or opening another tab keeps the original expiry. After the hour, the next page load asks for access again, and requests from a page that's already open, such as `fetch` calls, get HTTP 401. Use Production for incoming webhooks and other external server integrations. See [Preview only](/docs/apps-runtime#preview-only).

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

## Publish to Production

Each environment stores uploaded files separately from builds. Before you publish a change that uses a file uploaded through Apps AI or the CLI, [copy the file to Production](/docs/store-app-files#add-a-file-with-apps-ai).

Publishing makes Production serve the exact Preview build you select. Deploy later changes to Preview before publishing them.

- **The current Preview.** On the Production card, choose **Publish v7** (the button shows the build number).
- **Another ready build.** Under **Riwayat → Versi**, find the build number. Choose **Rollback** if it’s older than the current Production build, or **Publish** otherwise. The current Production build has no promotion button.
- **Build and publish in one step.** Choose **Perbarui & publish** (Update & publish), or **Buat Preview & publish** for the first build. Scalev builds the latest source, deploys it to Preview, and then publishes the same build.

With the CLI:

| Command | What it does |
| --- | --- |
| `scalev apps publish --deployment DEPLOYMENT_ID` | Publishes that Preview build. |
| `scalev apps deploy --publish` | Builds once, deploys to Preview, then publishes the same build. With `--json`, the output has `preview`, `production`, `preview_url`, and `published_url`. If publishing fails after Preview succeeds, run `scalev apps publish` with the Preview deployment ID. |

To publish only the build you reviewed, capture its deployment ID when you deploy. This example uses `jq`. Open the Preview URL it prints and check the release before continuing.

```sh
preview=$(scalev apps deploy --json)
printf '%s\n' "$preview" | jq -r .preview_url
deployment_id=$(printf '%s\n' "$preview" | jq -er .deployment_id)
```

After you verify the build, publish it from the same shell.

```sh
scalev apps publish --deployment "$deployment_id"
```

## Roll back or take Production offline

- **Roll back.** In **Riwayat → Versi**, choose **Rollback** next to an earlier ready build. With the CLI, run `scalev apps rollback --deployment DEPLOYMENT_ID`. Any ready build can be the target. Production's data and secrets stay as they are.
- **Take Production offline.** Choose **Nonaktifkan Production** (Deactivate Production), or run `scalev apps unpublish`. Production stops serving the app. Its [Durable Objects](/docs/apps-database#scale-with-your-own-durable-objects) stop too: their alarms stop running your code, and their WebSockets close. Data stays. Preview keeps working, and you can publish again later.

## Deploy to Preview automatically

Turn on **Deploy otomatis ke Preview** (Deploy to Preview automatically) on the app page. Then every new commit on the default branch deploys to Preview: Apps AI commits, pushes to the Scalev remote, and pushes to a connected GitHub repository.

- Scalev waits a few seconds, so a burst of commits deploys once, as the newest commit.
- Each commit gets a single automatic Preview build.
- For CLI uploads, run `scalev apps deploy` to update Preview.
- Production changes only when you publish.

Turning it on or off requires both **Apps Update** and **Apps Deploy**. In the API, set `auto_preview` with [Update an app](/reference/renamehostedapp).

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

## After deployment

Open your Production URL in a fresh browser session. Check the changed page and confirm that private routes still require sign-in. [Inspect logs and errors](/docs/manage-apps#monitor-an-environment) if a request fails.

See [Manage your app](/docs/manage-apps) for domains, permissions and recovery of deleted apps. Check [hosting limits and costs](/docs/apps-hosting-billing#limits) before increasing traffic.
