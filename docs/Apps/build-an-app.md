---
title: "Build your first app"
excerpt: "Start with Apps AI or the Scalev CLI. Both paths end with a working app in a private Preview."
deprecated: false
hidden: false
metadata:
  robots: index
---

Create a one-page site for a print shop and check it at a private Preview URL. Choose **one** path below. You’ll need [Apps access](/docs/about-apps#before-you-start). To create an app, you also need an available slot and **Apps Create**. **Apps Update** lets you open Apps AI. **Apps Deploy** lets you build and open Preview.

Already have code? [Configure an existing project](/docs/apps-runtime#use-an-existing-codebase) or [clone an app with Git](/docs/manage-apps#work-on-the-same-source-with-git).

## Build with Apps AI

1. In the dashboard, open **Apps** and choose **Buat app** (Create app). Enter `Print Studio` in **Nama app** and choose **Buat app**. The dashboard asks only for a name. You describe what to build in Apps AI.
2. On the app page, choose **Buka Apps AI** (Open Apps AI). In the new tab, send this request.

   > Create a simple static page titled Print Studio. Show “Open Monday to Friday” beneath the heading. Use only text and CSS.

3. Check both lines in the private draft. Ask Apps AI to replace the second line with “Open Monday to Saturday”. Check the draft again. Each request uses Volt. Apps AI saves file changes as Git commits.
4. Return to the dashboard and open the **App** tab. Choose **Buat Preview** (Create Preview) for the first build, or **Perbarui Preview** (Update Preview) if you have newer changes. When the build is ready, choose **Buka Preview** (Open Preview).

[Check your Preview](#check-your-preview) before publishing.

## Build on your computer

Install [Scalev CLI](/docs/scalev-cli#install-the-cli) with Node.js 22 or later. Start in a new, empty folder so the CLI can offer starter files.

```sh
mkdir print-studio
cd print-studio
scalev apps setup
```

1. If prompted, sign in through the browser and approve access. If the CLI offers several businesses, select one in the terminal.
2. Under **Choose an app**, choose **Create a new app** and enter `Print Studio`. If you already created the app in the dashboard, select it by name.
3. In the terminal, choose **Static website** for this example. The CLI links the folder and creates the files.

### Choose a CLI starter

| CLI starter | Use it for |
| --- | --- |
| **Static website** | A page that runs entirely in the browser |
| **Server with SQLite** | A server with a shared [SQLite database](/docs/apps-database) |
| **Real-time app with Durable Objects** | A [chat app](/docs/build-a-real-time-app-with-durable-objects) with independent rooms |

The starter menu appears only in an empty folder. Even a hidden `.git` directory counts. If you have [existing files](/docs/apps-runtime#use-an-existing-codebase), setup skips the menu. To work on source saved in Scalev, [clone it with Git](/docs/manage-apps#work-on-the-same-source-with-git) into an empty folder.

### Edit and deploy the static site

Replace the contents of `<main>` in `index.html` with the following HTML.

```html
<h1>Print Studio</h1>
<p>Open Monday to Saturday</p>
```

Install the dependencies and run your app locally.

```sh
npm install
scalev apps dev
```

Open the address the CLI prints, usually `http://localhost:8792`. Check the page, then stop the server with **Ctrl+C**. Before deploying, check the selected business with `scalev auth` and the linked app with `scalev apps get`.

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

Ready to save data? [Build a task list with SQLite](/docs/build-a-crud-app) using the CLI’s **Server with SQLite** starter.

### Scale with your own Durable Objects

For independent chat rooms, [choose how to split your data](/docs/apps-database#scale-with-your-own-durable-objects) and [build a real-time chat app](/docs/build-a-real-time-app-with-durable-objects) with the CLI’s **Real-time app with Durable Objects** starter.
