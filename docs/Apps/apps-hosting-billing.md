---
title: "Hosting, limits and Volt"
excerpt: "Check which allowances Preview and Production share. Estimate your costs before publishing an app or enabling a job."
deprecated: false
hidden: false
metadata:
  robots: index
---

[AI generation](/docs/generate-with-ai) has separate Volt charges and spending controls. Generated files count toward storage in the environment that created them.

Open **Apps → your app → Billing** to see the current Volt price for each meter, how much you've used this month and how much of each free allowance remains. **Volt untuk Hosting** shows daily hosting charges. **Volt untuk AI** shows what you spent editing the app with Apps AI. You can incur hosting charges even if you wrote all the code yourself.

**Each app gets its own free allowances.** Hosted Preview and Production share them. If one app goes over an allowance, the app stays online and Scalev charges your business in Volt for the excess. Other apps keep their own allowances.

## What counts toward hosting?

| Meter | Included per app | Price shown per | What counts |
| --- | ---: | --- | --- |
| Requests | 100,000 per month | 1,000 requests | Each HTTP request, including static files and shared cache hits. A WebSocket counts once when it connects. Each email event handler invocation counts once. Each scheduled or manual job dispatch counts as four. |
| Database writes | 100,000 rows per month | 1,000 rows written | Rows your app writes across its Durable Objects. One operation can write many rows. |
| Database time | 10 hours per month | Hour | The combined time your Durable Objects stay awake. Two objects awake for an hour each use two hours. |
| Database storage | 100 MB | GB per month | Data stored in your app's Durable Object databases. |
| File storage | 1 GB | GB per month | Uploads and metadata in [file storage](/docs/store-app-files). Scalev stores build assets separately. |

Volt prices can change daily with the exchange rate between the US dollar and the Indonesian rupiah. Scalev bills the exact quantity above each allowance. For example, 250 extra requests cost one quarter of the price shown for 1,000 requests.

The first three meters reset at the start of each UTC calendar month. Storage works differently. Scalev measures the peak stored in each database namespace and file bucket each day, then adds the measurements across both environments. The dashboard shows the latest measured day. You pay only that day's share of storage above each allowance. For example, if you store 1.5 GB of files for one day in a 30-day month, Scalev charges for 0.5 GB for that day, or 1/30 of the monthly charge for 0.5 GB.

Your private editor draft, local development, and Scalev's health checks use zero hosting requests. Files count toward hosted Preview storage as soon as you upload them.

## Check current prices

The CLI shows the same prices as **Billing**. Run this command to see all five rates.

```sh
scalev apps usage --json | jq '.current_prices'
```

Each price gives the exact `volt` amount as a decimal string, the quantity `per`, and the `unit`. For example, `requests.volt` covers `requests.per` requests. For storage, `gb_month` means one GB (1,000,000,000 bytes) stored for a month.

The [usage API](/reference/gethostedappsusage) returns current prices even when you select a past month. Use `charges` for the actual daily deductions. If `current_prices` is `null`, you can still read usage and charges while prices are temporarily unavailable.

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

## Estimate a scheduled job

Suppose your app runs a job every five minutes in both Preview and Production for a 30-day month.

| Activity | Hosting requests |
| --- | ---: |
| Preview (8,640 runs × 4) | 34,560 |
| Production (8,640 runs × 4) | 34,560 |
| Other HTTP requests across both environments | 40,000 |
| **Total** | **109,120** |
| **Requests above the free allowance** | **9,120** |

At today’s price, multiply the rate shown for 1,000 requests by 9.12 to estimate the request cost. Running that job only in Production would bring the total to 74,560 requests. The other four meters still apply. A job that writes to your database also contributes to database usage.

A job counts once in **Monitoring** and four times toward hosting requests, even when it fails or times out. Skipped runs use zero requests. See [Schedule background jobs](/docs/schedule-background-jobs) to change the frequency or restrict a job to one environment.

From your linked app directory, compare activity and enabled jobs in each environment.

```sh
scalev apps metrics --env preview --range 24h
scalev apps metrics --env production --range 24h
scalev apps schedules list --env preview
scalev apps schedules list --env production
```

These commands show activity for one environment at a time. Use **Billing** for the combined usage and actual Volt charges.

### Read business usage through the API

Use a restricted API key with `hosted_app:read` to [read monthly hosting usage](/reference/gethostedappsusage). Omit `month` for the current UTC month.

```sh
curl --fail-with-body -H "Authorization: Bearer $SCALEV_API_KEY" \
  "https://api.scalev.com/v3/hosted-apps/usage?month=2026-11"
```

Match the app’s `app_id` in the `apps` array to the `app.id` returned by [Read an app](/reference/gethostedapp). In a linked folder, you can check the same values with the CLI.

```sh
scalev apps get --json | jq -r '.app.id'
scalev apps usage --json --month 2026-11 | jq '.apps[] | {app_id, name, volt_charged}'
```

Existing integrations can keep reading `project`, `projects` and `project_id`. Each pair contains the same data.

Each meter reports the amount used, the full free allowance and the billable excess in its own units. The app's `charges` list shows only days that cost Volt, newest first. The top-level `volt_charged` covers the whole business. The `suspended` flag always describes the current state.

## When does Scalev deduct Volt?

Scalev processes each completed UTC day the following day. Today's activity can appear in **Monitoring** before it appears in **Billing**. Scalev debits Volt only for usage above each app's allowances.

Scalev rounds each app's running monthly charge up to whole Volt and deducts only the increase. For example, if the running charge rises from 1.2 to 1.8 Volt, the rounded total stays at 2 Volt. The next increase to 2.1 Volt brings the total to 3 Volt, so the new debit is 1 Volt.

Your business's Volt history combines the apps' daily charges into one **Apps** entry. Open each app's **Billing** tab to see its share.

## If your apps become unavailable

Hosting charges can take your business's Volt balance below zero. If it stays negative for seven days, Scalev suspends the business's apps. Visitors can receive HTTP 503, scheduled jobs stop, and app email events are skipped. Your data stays in place.

1. Check the suspension notice under **Apps**. The notice confirms whether suspension caused the 503.
2. Choose **Top up Volt** and bring the balance back to zero or above. Scalev restores the active releases automatically.
3. Allow time for access to return. Check the app URL and run `scalev apps health --env production`. Check the **Schedule** tab for skipped jobs before running anything manually.

An active Durable Object can keep running for up to five minutes after suspension. If its alarm fires while the app is suspended, Scalev moves the alarm forward by a day. The alarm keeps its new time when access returns.

## If you switch to a lower paid plan

Your existing apps stay available and published apps stay online. The dashboard and CLI share the same app limit. For example, if you have three apps and switch to Lite, you can keep editing all three. To create another app, you need an available slot. Only active apps count toward the limit.

## If you move to Free

Apps becomes read-only on Free.

- Every published app is taken out of Production. Preview keeps serving its last build, and members with **Apps Deploy** can still open it and view or reset its access code.
- Builds that were waiting fail, and automatic Preview stops.
- You can still open apps and read logs, metrics, and secret names. You can also take Production offline, move apps to Sampah, delete secrets, remove domains, and disconnect GitHub.

Creating, editing, deploying, publishing, and uploading return `403 apps_not_allowed` until you upgrade. After upgrading, publish each app when you're ready.

For a breakdown of your app’s traffic, [monitor an environment](/docs/manage-apps#monitor-an-environment). To free an active app slot, [move an app to Sampah](/docs/manage-apps#delete-or-restore-an-app).
