---
title: "Apps hosting and Volt"
excerpt: "Check your project's free allowances, estimate scheduled job usage, and understand daily hosting charges."
deprecated: false
hidden: false
metadata:
  robots: index
---

Open **Apps → your project → Billing** to see how much hosting your app has used this month. **Volt untuk Hosting** shows daily hosting charges. **Volt untuk AI** shows what you spent editing the app with Apps AI. You can incur hosting charges even if you wrote all the code yourself.

**Each project gets its own free allowances.** Hosted Preview and Production share them. If one app goes over an allowance, the app stays online and Scalev charges your business in Volt for the excess. Other projects keep their own allowances.

## What counts toward hosting?

| Meter | Included per project | What counts |
| --- | ---: | --- |
| Requests | 100,000 per month | Each HTTP request, including static files and shared cache hits. A WebSocket counts once when it connects. Each email event handler invocation counts once. Each scheduled or manual job dispatch counts as four. |
| Database writes | 100,000 rows per month | Rows your app writes across its Durable Objects. One operation can write many rows. |
| Database time | 10 hours per month | The combined time your Durable Objects stay awake. Two objects awake for an hour each use two hours. |
| Database storage | 100 MB | Data stored in your app's Durable Object databases. |
| File storage | 1 GB | Uploads and metadata in [file storage](/docs/store-app-files). Files packaged with your build don't use this storage. |

The first three meters reset at the start of each UTC calendar month. Storage works differently. Scalev measures the peak stored in each database namespace and file bucket each day, then adds the measurements across both environments. The dashboard shows the latest measured day. You pay only that day's share of storage above each allowance. For example, if you store 1.5 GB of files for one day in a 30-day month, Scalev charges for 0.5 GB for that day, or 1/30 of the monthly charge for 0.5 GB.

Your private editor draft, local development, and Scalev's health checks use no hosting requests. Files you upload to hosted Preview count toward its file storage even if you haven't published the app.

## Estimate a scheduled job

Suppose your app runs a job every five minutes in both Preview and Production for a 30-day month.

| Activity | Hosting requests |
| --- | ---: |
| Preview (8,640 runs × 4) | 34,560 |
| Production (8,640 runs × 4) | 34,560 |
| Other HTTP requests across both environments | 40,000 |
| **Total** | **109,120** |
| **Requests above the free allowance** | **9,120** |

Running that job only in Production would bring the total to 74,560 requests. The other four meters still apply. A job that writes to your database also contributes to database usage.

A job counts once in **Monitoring** and four times toward hosting requests, even when it fails or times out. Skipped runs use no requests. See [Schedule background jobs](/docs/schedule-background-jobs) to change the frequency or restrict a job to one environment.

From your linked project directory, compare activity and enabled jobs in each environment.

```sh
scalev metrics --env preview --range 24h
scalev metrics --env production --range 24h
scalev schedules list --env preview
scalev schedules list --env production
```

These commands show activity for one environment at a time. Use **Billing** for the combined usage and actual Volt charges.

### Read business usage through the API

Use a restricted API key with `hosted_app:read` to [read monthly hosting usage](/reference/gethostedappsusage). Omit `month` for the current UTC month.

```sh
curl --fail-with-body -H "Authorization: Bearer $SCALEV_API_KEY" \
  "https://api.scalev.com/v3/hosted-apps/usage?month=2026-11"
```

Find your `project_id` in `projects`. Each meter reports the amount used, the full free allowance and the billable excess in its own units. The project's `charges` list shows only days that cost Volt, newest first. The top-level `volt_charged` covers the whole business. The `suspended` flag always describes the current state.

## When does Scalev deduct Volt?

Scalev processes each completed UTC day the following day. Today's activity can appear in **Monitoring** before it appears in **Billing**. If your projects stay within their allowances, you won’t see a hosting debit.

Scalev rounds each project's running monthly charge up to whole Volt and deducts only the increase. For example, if the running charge rises from 1.2 to 1.8 Volt, the rounded total stays at 2 Volt. The next increase to 2.1 Volt brings the total to 3 Volt, so the new debit is 1 Volt.

Your business's Volt history combines the projects' daily charges into one **Apps** entry. Open each project's **Billing** tab to see its share.

## If your apps become unavailable

Hosting charges can take your business's Volt balance below zero. If it stays negative for seven days, Scalev suspends the business's apps. Visitors can receive HTTP 503, scheduled jobs stop, and app email events are skipped. Your data stays in place.

1. Check the suspension notice under **Apps**. A 503 alone doesn't tell you the cause.
2. Choose **Top up Volt** and bring the balance back to zero or above. Scalev restores the active releases automatically.
3. Allow time for access to return. Check the app URL and run `scalev health --env production`. Check the **Schedule** tab for skipped jobs before running anything manually.

An active Durable Object can keep running for up to five minutes after suspension. If its alarm fires while the app is suspended, Scalev moves the alarm forward by a day. Restoring access does not move it back.
