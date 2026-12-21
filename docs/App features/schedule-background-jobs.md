---
title: "Schedule background jobs"
excerpt: "Run a Worker function on a schedule. Choose where it runs and check what it will cost before deploying."
deprecated: false
hidden: false
metadata:
  robots: index
---

Use a managed job to sync inventory, produce a daily report or clean up expired files on a schedule. Scalev calls a named function directly inside your Worker, independently of website traffic, domains and browser sessions. Use a [Durable Object alarm](/docs/apps-database#scale-with-your-own-durable-objects) for a reminder tied to one object. Each object still owns its own alarm independently.

## Define a scheduled handler

[Install the CLI](/docs/scalev-cli#install-the-cli). Put the following in `scalev.json`. Keep your existing app ID, build command and assets if you have them. This example runs at 08:00 Jakarta time, only after you publish to Production. Restrict real email, inventory writes and other customer-facing changes to Production unless the testing environment uses isolated services.

```json
{
  "version": 1,
  "worker": "src/worker.js",
  "schedules": [
    {
      "name": "daily-report",
      "handler": "dailyReport",
      "cron": "0 8 * * *",
      "timezone": "Asia/Jakarta",
      "environments": ["production"]
    }
  ]
}
```

Save this Worker in `src/worker.js`. The database accepts one report per Jakarta calendar day. Running it twice on the same day is safe.

```js
import { DurableObject } from "cloudflare:workers";

export class App extends DurableObject {
  record(date) {
    const sql = this.ctx.storage.sql;
    sql.exec("CREATE TABLE IF NOT EXISTS reports (day TEXT PRIMARY KEY)");
    sql.exec("INSERT OR IGNORE INTO reports (day) VALUES (?)", date);
  }

  async fetch() {
    return new Response("Report service");
  }
}

export async function dailyReport(event, env) {
  const date = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Jakarta"
  }).format(new Date(event.scheduledTime));
  await env.APP.getByName("main").record(date);
}
```

The handler receives `event.name`, a unique `event.runId`, `event.scheduledTime` as an ISO UTC timestamp, `event.environment` (`preview`, `production` or `local`) and `event.trigger` (`scheduled` or `manual`). Use `env.APP` for the default object or your own declared namespace, for example `env.ROOMS.getByName("lobby")`. Each hosted environment supplies its own SQLite data, `env.FILES` and [secrets](/docs/hosted-app-secrets). Await all work. Keep the handler private. Store credentials in secrets and keep them out of source code and logs.

Each hosted run, automatic or manual, can use up to 2 seconds of CPU time and 1,000 subrequests. The 60-second deadline includes network waits. For example, a 10-second wait for a supplier API uses 10 seconds of elapsed time. CPU time measures active processing.

## Choose when it runs

Give every entry a unique `name` of up to 64 letters, digits, underscores or hyphens starting with a letter. `handler` must name an exported function in the Worker entry. Each environment supports five schedules per app.

Use a five-field cron expression with minute, hour, day of month, month and day of week. `*/15 * * * *` runs at minutes 0, 15, 30 and 45. Occurrences must be at least five minutes apart, including across an hour boundary. For example, `*/7 * * * *` includes minute 56 and then minute 0 only four minutes later. The default time zone is UTC. Set `timezone` to an IANA name such as `Asia/Jakarta`. A local time skipped by daylight saving is missed. A repeated time runs once.

**Omitting `environments` enables both Preview and Production.** Select `["preview"]` or `["production"]` to limit activation. A Preview deployment, including an automatic deployment after a Git push or Apps AI commit, starts new Preview jobs. Automatic runs start only in hosted environments.

## Estimate usage before deploying

Each dispatch counts as four hosting requests. Preview and Production share an allowance. [Estimate job and visitor traffic together](/docs/apps-hosting-billing#estimate-a-scheduled-job) before activating a schedule.

| Frequency | Runs in 30 days | Hosting requests in one environment |
| --- | ---: | ---: |
| Every five minutes | 8,640 | 34,560 |
| Every 15 minutes | 2,880 | 11,520 |
| Hourly | 720 | 2,880 |
| Daily | 30 | 120 |

Multiply by the number of environments. Each dispatch, including a manual run, failure or timeout, counts as four requests and one execution in Monitoring. Skipped, blocked and duplicate occurrences use zero requests. A job can also use database time, write rows or store files. Calendar months, pauses and daylight saving can change the total.

## Test and manage jobs

Start with `scalev apps schedules run daily-report --local`. It uses local storage and zero hosting requests. External services your code calls may still make real changes. Use test credentials. [Deploy the app](/docs/deploy-a-hosted-app) and select the environment in the **Schedule** tab. The dashboard calls each job a Task. This example appears in Production after you publish. You need **Apps Deploy** to control runs. Choose **Pause** to stop automatic runs or **Resume** to restart at the next scheduled time. **Run now** runs the job once and leaves its pause state unchanged.

The following commands are independent. Choose the action and environment you intend.

```sh
scalev apps schedules run daily-report --local
scalev apps schedules list --env preview
scalev apps schedules list --env production --json
scalev apps schedules pause daily-report --env production
scalev apps schedules run daily-report --env production --idempotency-key report-check-1
scalev apps schedules history daily-report --env production --json
scalev apps schedules resume daily-report --env production
```

Use `--json` for scripts. Reuse the same idempotency key for a lost manual response within seven days. A fresh key represents a new action. For external changes use a business identifier such as an invoice number and billing date to prevent a second charge even across separate runs.

[Scalev MCP](/docs/scalev-mcp-connector) clients can discover `listHostedSchedules` and `listHostedScheduleRuns` with `hosted_app:read`. `updateHostedSchedule` (PATCH `{"paused":true}`) and `runHostedSchedule` (POST `{"idempotency_key":"report-check-1"}`) require `hosted_app:deploy`. Use `/v3/hosted-apps/{id}/environments/{env}/schedules`, append `/{name}` for pause or resume and `/{name}/runs` for history or a manual run. History accepts `page_size` (1–100) with either `next_cursor` or `previous_cursor`.

## Troubleshoot a run

- **Missing or paused**. Check the selected environment and artifact. Publishing and rolling back use the chosen build. Pauses survive a redeploy by name. Removing a job stops it. Recent history remains available by name via the API or CLI. A failed deployment keeps the previous release.
- **Skipped**. An overlapping or missed job is skipped. Check your plan, the suspension notice under **Apps**, and the deployment state. Taking Production offline stops Production jobs. Moving an app to **Sampah** stops jobs in both environments. After a plan downgrade you can still read history and pause jobs.
- **Failed or timed out**. In **Schedule**, open **Riwayat 7 hari** for the job. For runs with a request ID, choose **Log server**. You need `hosted_app:logs:read`. Verify the correct environment's secrets. Check the [execution limits](/docs/apps-hosting-billing#limits) for CPU time, subrequests and elapsed time.
- **Uncertain**. Verify any external effects before another manual run. Scalev runs each occurrence at most once and proceeds directly to the next scheduled time.

## Try a cookbook

[Sell software by subscription](/docs/sell-subscription-software-with-scalev) and schedule a reconciliation check for missed events.
