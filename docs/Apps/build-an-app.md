---
title: "Build your first app"
excerpt: "Start with Apps AI or the Scalev CLI. Both paths end with a working app in a private Preview."
deprecated: false
hidden: false
metadata:
  robots: index
---

Create a one-page site for a print shop and check it at a private Preview URL. Choose **one** path below. You’ll need [Apps access](/docs/about-apps#before-you-start) and an available app slot.

Already have code? [Configure an existing project](/docs/apps-runtime#use-an-existing-codebase) or [clone an app with Git](/docs/manage-apps#work-on-the-same-source-with-git).

## Build with Apps AI

1. Open **Apps** in the dashboard. Choose **Buat app** (Create app), enter a name such as **Print Studio** in **Nama app** and choose **Buat app**.
2. Choose **Buka Apps AI** (Open Apps AI). Ask for a page with a change you can verify.

   > Create a simple static page titled Print Studio. Show “Open Monday to Friday” beneath the heading. Use only text and CSS.

3. Check both lines in the private draft. Ask Apps AI to replace the second line with **Open Monday to Saturday**. Check the draft again. Each request uses Volt. Apps AI saves file changes as Git commits.
4. Choose **Buat Preview** (Create Preview), then **Buka Preview** (Open Preview). If a build already exists, choose **Perbarui Preview** (Update Preview) for the latest change.

[Check your Preview](#check-your-preview) before publishing.

## Build on your computer

Install [Scalev CLI](/docs/scalev-cli#install-the-cli) with Node.js 22 or later. In a terminal, run the following commands.

```sh
mkdir print-studio
cd print-studio
scalev apps setup
```

1. Sign in through the browser if prompted. Approve the businesses the CLI can access, then select the right business in the terminal.
2. Choose **Create a new app**, name it **Print Studio** and select **Static website**. The CLI links this folder and creates the starter files.
3. Replace the contents of `<main>` in `index.html` with the following HTML.

```html
<h1>Print Studio</h1>
<p>Open Monday to Saturday</p>
```

Install the dependencies and run your app locally.

```sh
npm install
scalev apps dev
```

Open the address the CLI prints, usually `http://localhost:8792`. Check the page, then stop the server with **Ctrl+C**. Confirm the app and business with `scalev apps get` before deploying.

```sh
scalev apps deploy --json
scalev apps preview open
```

Save the `deployment_id` from the deploy result. You can use it to publish the exact build you reviewed.

### Use a coding agent

The **Coding agent & CLI** card on the app page gives you a prompt for your coding agent. Guided setup installs the `scalev-apps` skill. See [Install skills for your agent](/docs/scalev-cli-automation#install-skills-for-your-agent) to add or update skills.

## Check your Preview

You should see **Print Studio** and **Open Monday to Saturday**. If the hours are wrong, check which version you deployed. An edit to your local files or draft needs a new Preview build. You can [share Preview privately](/docs/deploy-a-hosted-app#share-a-preview) with a teammate.

**You can stop here for a private demo.** When you're ready for customers, [publish the reviewed build](/docs/deploy-a-hosted-app#publish-to-production). To keep editing, you can switch between [Apps AI and Git](/docs/manage-apps#work-on-the-same-source-with-git).

## Try a cookbook

Ready to save data? [Build a task list with SQLite](/docs/build-a-crud-app) using the **Server with SQLite** starter.

### Scale with your own Durable Objects

For independent chat rooms, [choose how to split your data](/docs/apps-database#scale-with-your-own-durable-objects) and [build a real-time chat app](/docs/build-a-real-time-app-with-durable-objects) with the **Real-time app with Durable Objects** starter.
