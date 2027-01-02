---
title: "Manage your app"
excerpt: "Connect a repository, add a domain, give teammates access and investigate issues after launch."
deprecated: false
hidden: false
metadata:
  robots: index
---

Manage the source, permissions and domains for an existing app. For builds, publishing and recovery from a failed release, see [Deploy and roll back](/docs/deploy-a-hosted-app).

## Work on the same source with Git

Apps AI and Git share the same source. A CLI deployment uploads a build. To make your local edits available to Apps AI, push a Git commit. To work on existing source, including Apps AI's commits, start in an empty folder. Run `scalev apps setup`. Select the app by name and choose **Clone existing source with Git**. The CLI clones into the current folder and links it to the app.

If the source is already on your computer, [link the existing codebase](/docs/apps-runtime#use-an-existing-codebase) first. From that Git repository, add the Scalev remote and push.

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
| **Apps Secrets Read** | See secret names, status and readable variable values | `hosted_app:secrets:read` |
| **Apps Secrets Preview Write** | Manage Preview secrets and variables | `hosted_app:secrets:preview:write` |
| **Apps Secrets Production Write** | Manage Production secrets and variables | `hosted_app:secrets:production:write` |

Reading the private Preview email inbox requires the separate dashboard permission `hosted_app:email:read`. Production messages use `email:list`. See [Send transactional email](/docs/send-transactional-email).

Request secret scopes explicitly with `scalev auth login --with-secrets`.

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

## Delete or restore an app

In **Apps**, open the app and scroll to the bottom of the **App** tab. If the app is published, choose **Nonaktifkan Production** and confirm. Wait for any active deployment or Apps AI request to finish. Choose **Hapus app**, then **Lanjut ke verifikasi**, then enter the code from your account email or authenticator app and choose **Pindahkan ke Sampah**.

The app leaves the active list and frees its slot immediately. Preview and scheduled tasks stop. Your code, secrets, files, databases, and release history stay available for recovery for **24 hours**. **Sampah** can hold any number of apps.

To undo deletion, choose **Sampah** in the **Apps** toolbar and choose **Pulihkan** before the displayed deadline. You need an eligible plan and a free active app slot. If all slots are in use, move another app to **Sampah** first. Restoring brings back the existing Preview. Publish Production separately.

After the deadline, recovery closes and Scalev permanently removes app data from its active systems. Cleanup retries if a provider is unavailable. This includes the Scalev Git remote, Apps AI conversations, deployments, secrets, and both environments' databases and uploaded files. Your GitHub repository, local clones, domain registration, and independent billing records remain. Provider logs and backups follow their retention periods.

Use the dashboard with the **Apps Delete** permission to delete or restore an app.

To integrate with Apps directly, start with [List apps](/reference/listhostedapps) in the API reference.
