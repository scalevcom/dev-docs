---
title: "About Apps"
excerpt: "Choose how to build your app, check plan requirements and understand Draft, Preview and Production."
deprecated: false
hidden: false
metadata:
  robots: index
---

**Scalev Apps** gives your website, internal tool or API its own web address. Scalev hosts the build, runs your server code and stores your data. You can start in the dashboard with Apps AI, use your own code with the Scalev CLI, or switch between them on the same project.

## What can you build?

A print shop could publish a quote calculator, keep a shared queue of print jobs, or give an AI assistant a tool to check paper stock. Choose the simplest setup that fits your app.

| What you need | Start with |
| --- | --- |
| A page or calculator that runs in the browser | A static website |
| A server API, private credentials or records shared across visitors | A Worker with [SQLite](/docs/apps-database) and [server-side secrets](/docs/hosted-app-secrets) |
| A live conversation or shared document | A [Durable Object per room or document](/docs/apps-database#scale-with-your-own-durable-objects) |

If you're creating a sales or checkout page around Scalev products, you can also [create an HTML landing page](/docs/create-landing-page-html-mode). To build an integration that other merchants authorize, see [OAuth Apps](#what-are-oauth-apps).

## Before you start

- Check that **Apps** is available for your business on Lite, Basic, Pro or Ultimate. The dashboard shows how many active apps your plan allows.
- Check your [team permissions](/docs/manage-apps#give-your-team-access) to create, edit and deploy the app.
- Each Apps AI request uses Volt. Each app also has hosting allowances that Preview and Production share. Check **Billing** for separate AI and hosting charges. See [Hosting, limits and Volt](/docs/apps-hosting-billing).

## How do changes reach my customers?

You can edit a draft or work locally while customers keep using your published version.

| Stage | Who can open it | When it changes |
| --- | --- | --- |
| Draft | Members of your business, in Apps AI | With every Apps AI request or pushed commit |
| Preview | Members with **Apps Deploy** and anyone with a shared Preview link or access code | When you deploy a version to Preview, or on every commit if you turn on automatic Preview |
| Production | Your customers, at a Scalev address or your own domain | Only when you publish a Preview build |

If a release has a problem, you can [roll Production back](/docs/deploy-a-hosted-app#roll-back-or-take-production-offline) to an earlier build.

Preview and Production have separate databases, files and secrets. Publishing promotes your code. It leaves Production data in place. If you [connect your Scalev business](/docs/use-the-scalev-api-in-apps), both environments can reach the same live business records.

## What are OAuth Apps?

Use **Apps** to host your code. An **OAuth App** lets a merchant give an integration access to their Scalev business. For example, an accounting tool can ask to read a merchant’s orders.

- To [register an integration](/docs/authorization-with-o-auth), go to **Settings → Developers → OAuth Apps**.
- To review or revoke integrations your business has authorized, go to **Settings → OAuth Apps**.

## Next steps

[Build your first app](/docs/build-an-app) and check it in private Preview. Then [deploy and roll back](/docs/deploy-a-hosted-app) or check the [runtime and configuration](/docs/apps-runtime) for an existing project.

When you need more features, [store uploads](/docs/store-app-files), [generate content with AI](/docs/generate-with-ai), [schedule background jobs](/docs/schedule-background-jobs) or [send transactional email](/docs/send-transactional-email).

## Try a cookbook

- [Build a task list with SQLite](/docs/build-a-crud-app) to manage print jobs.
- [Generate a product video](/docs/generate-a-product-video) from a photo and deliver it to the buyer.
- [Host an MCP server](/docs/host-an-mcp-server) to give an AI client a tool.
- [Sell skills over MCP](/docs/sell-mcp-skills) to let buyers use your service with their own AI clients.
