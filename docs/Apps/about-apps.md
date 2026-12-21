---
title: "About Apps"
excerpt: "Build a website or web tool for your business with Apps AI or your own code, and let Scalev host it."
deprecated: false
hidden: false
metadata:
  robots: index
---

**Apps** lets you build a website or web tool for your business and have Scalev host it. Customers and teammates open the app at its own web address in their browser. Scalev runs the server.

## When would I use an app?

Imagine you run a print shop. Your landing page shows wedding invitation designs, but couples still message you to ask how much 100 or 250 invitations would cost. You could build a quote calculator where they choose a design, paper, and quantity and see an estimate immediately. A link beside the designs takes them from the landing page to the calculator.

An app can also be a place to publish. For example, a cooking school could have a recipe site where teachers write recipes and students find them by ingredient. You decide what people can see and do in the app.

## How do I build one?

- **Apps AI.** Describe what you want in the dashboard. Apps AI writes the code and shows you a private draft to try. Each request uses Volt.
- **Your own code.** You or your developer build the app on a computer with any coding tools, then deploy it with the Scalev CLI.

You can use both on the same app. Apps AI saves its work as Git commits, so a developer can pull a change made in Apps AI, continue it locally, and push it back.

Apps hosts static sites, browser apps built with frameworks such as React or Vue, and apps with a server-side API that runs on Cloudflare Workers. See [supported languages and frameworks](/docs/build-an-app#supported-languages-and-frameworks).

## How do changes reach my customers?

Every app moves a change through three stages, so you can test it before customers see it.

| Stage | Who can open it | When it changes |
| --- | --- | --- |
| Draft | Members of your business, in Apps AI | With every Apps AI request or pushed commit |
| Preview | People you give access to: members with **Apps Deploy**, and anyone you share the Preview link or access code with | When you deploy a version to Preview, or on every commit if you turn on automatic Preview |
| Production | Your customers, at a Scalev address or your own domain | Only when you publish a Preview build |

While customers use Production, you can keep working on your next change in Preview. If a release has a problem, roll Production back to an earlier build.

## What does hosting cost?

Every app includes hosting for a certain amount of traffic, database use and file storage. Preview and Production share those amounts. Extra usage costs Volt, and your app keeps serving visitors. Open **Billing** on the app page to see hosting and Apps AI charges separately. See [Apps hosting and Volt](/docs/apps-hosting-billing) for the allowances and a worked example.

## What do I need?

- An active Lite, Basic, Pro, or Ultimate plan. Lite includes 1 active app, Basic 3, Pro 5, and Ultimate 10. If you [move to Free](/docs/deploy-a-hosted-app#if-you-move-to-free), you keep read-only access and your published apps go offline.
- Apps turned on for your business. The **Apps** page shows how many active apps your business can have.
- A role with Apps permissions. See [Give your team access](/docs/deploy-a-hosted-app#give-your-team-access).

## What are OAuth Apps?

**OAuth Apps** in Settings are integrations you authorize to access your Scalev business. For example, you might give an accounting tool permission to read your orders. Your print shop’s quote calculator belongs under **Apps**. The accounting connection belongs under **OAuth Apps**.

## Next steps

- [Build an app](/docs/build-an-app) with Apps AI or your own code.
- [Build a CRUD app](/docs/build-a-crud-app) with a shared task list and SQLite.
- [Host an MCP server](/docs/host-an-mcp-server) to give AI clients tools and sell skill access to buyers.
- [Deploy and manage an app](/docs/deploy-a-hosted-app): Preview, publishing, domains, and monitoring.
- [Store files uploaded to your app](/docs/store-app-files).
- [Use server-side secrets in an app](/docs/hosted-app-secrets).


## Background jobs

[Schedule background jobs](/docs/schedule-background-jobs) in the Worker and control them in the **Schedule** tab. Each run counts as four hosting requests. For example, a job running every five minutes in both environments uses 69,120 requests in 30 days.
