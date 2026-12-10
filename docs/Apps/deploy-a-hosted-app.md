---
title: "Deploy and manage an app"
excerpt: "Create a project, share a Preview, publish a specific version, and manage Production addresses and logs."
deprecated: false
hidden: false
metadata:
  robots: index
---

Open **Apps** in a business that has Apps enabled. Your role needs permission to list projects to see the menu and permission to read a project to open its details. Create a project by entering its name. On the project page you can open Apps AI, clone the source with Git, or connect a private GitHub repository. Each project has a hosted Preview and a separate Production environment. The pilot allows three active projects per business.

To give a teammate access, grant the relevant Apps permissions in the business’s role settings. For example, grant **List** and **Read** to someone who reviews projects. Add **Update** for someone who edits drafts, or **Deploy** for someone who publishes releases. Creating projects, archiving them, reading server logs and managing secrets each have their own permissions.

## Work from the same source

Open Apps AI to edit the private draft. A completed AI request that changes source creates one Git commit. You can continue editing those same files from your computer. The private Scalev Git remote uses `https://repo.scalev.app/git/PROJECT_ID.git`. The CLI configures Git authentication for that project when you clone it.

```sh
scalev git clone --project PROJECT_ID
cd PROJECT_ID
git log -1
```

If the source is already on your computer, run these commands inside its Git repository. Use this when an older project has only an uploaded build on Scalev.

```sh
scalev git remote add --project PROJECT_ID
git push -u scalev HEAD:main
```

To work through GitHub, enter the private repository name on the project page and choose **Hubungkan GitHub**. Grant the Scalev GitHub App access to that repository. The app must live at its root. Scalev can seed an empty repository from the project or import an existing repository. Review divergent histories before connecting. If the repository uses the old Scalev workflow that publishes on push, change the trigger to `workflow_dispatch` first.

While connected, use GitHub as the upstream for local changes. Apps AI reads its current branch before editing. If the branch advances during a turn or requires reviews, review the AI change in a pull request. Disconnecting makes the Scalev remote writable at the last synchronized commit.

Pushing a commit changes the draft. Choose **Update Preview** when you want a shareable build. **Publish** promotes the exact selected Preview artifact.

## Start in the editor or CLI

In the AI editor, describe the app and test the private draft. A completed AI request that edits source saves one commit. You can pull that commit locally. Choose **Create Preview** or **Update Preview** when you want to share it. AI generation uses Volt. Hosting requests use the business's hosting allowance.

To work locally, install Node.js 22 or later and get the business ID and project ID from the project page. To start a static app in a new directory, run the following commands with your own IDs.

```sh
npm install -g @scalev/cli
scalev login --business BUSINESS_ID
mkdir my-app
cd my-app
scalev init --template static
npm install
scalev link --project PROJECT_ID
scalev dev
```

Use the `sqlite` template for an app with server-side code and persistent SQLite. To create a project from an initialized directory, run `scalev link --name "Editorial CMS"` in place of the link command above. For an existing codebase, define your build command and asset directory in `scalev.json`. The CLI builds on your computer and uploads a verified archive of up to 20 MiB.

## Share a Preview and publish a release

| Action | What visitors see |
|---|---|
| `scalev deploy` or **Update Preview** | The new build at the project's stable `https://preview-<project-id>.scalev.app` address. Anyone with the link can open it unless your app implements its own access checks. Production keeps serving its current release. |
| `scalev publish --deployment PREVIEW_DEPLOYMENT_ID` or **Publish Preview** | Production serves that exact Preview build, even if you have since edited the draft. Get the deployment ID from `scalev deploy --json` or the project's deployment history. |
| `scalev deploy --publish` or **Update Preview & Publish** | Scalev builds once, updates Preview, then publishes the same artifact. If publishing fails after Preview succeeds, retry just the publish command with the successful Preview deployment ID. |
| `scalev rollback --deployment PREVIOUS_DEPLOYMENT_ID` | Production serves the selected earlier build. Its stored data and current secrets stay in place. |
| `scalev unpublish` | Production stops serving the app. The hosted Preview remains available. |

Each hosted environment has its own SQLite data and secret values. Publishing promotes code. It does not copy Preview data into Production. The business shares a monthly pilot allowance of 100,000 hosting requests across its apps. Public URL health checks are exempt.

For example, this shell workflow uses `jq` to capture the exact deployment you reviewed. Open the URL printed by the second command before running the publish command.

```sh
preview=$(scalev deploy --json)
printf '%s\n' "$preview" | jq -r .preview_url
deployment_id=$(printf '%s\n' "$preview" | jq -er .deployment_id)
scalev publish --deployment "$deployment_id"
```

## Deploy from CI

Commit the linked `scalev.json` and your build files. Supply a restricted `SCALEV_API_KEY` with `hosted_app:read` and `hosted_app:deploy` to the deployment step through your CI credential store. With this variable set, the CLI authenticates without a browser login.

For example, a GitHub Actions job on a trusted branch can use the commit SHA as the operation's idempotency key. Rerun the same command in the same working directory with the same key to resume an interrupted operation.

```sh
npm ci
npm install --global @scalev/cli@0.3.1
scalev deploy --publish --idempotency-key "$GITHUB_SHA" --json
```

## Choose the Production addresses

A published app starts with a Scalev address such as `my-catalog.scalev.app`. You keep the address when you rename the project. To serve the same release on your own hostname, open the project's **Domain** settings. Select a verified **Apps** domain, or add one there and follow the DNS instructions, including the ownership TXT record and the displayed CNAME target. Wait for verification and certificate setup before connecting it.

One app can connect one custom hostname. For example, use `catalog.example.com` if `example.com` already serves a storefront. An Apps connection uses the entire hostname. A path such as `example.com/catalog` cannot be connected independently. The selector shows eligible Apps domains, and your Commerce domains continue serving their existing sites.

You can enable the Scalev address, the custom address, both, or neither. Turning both off keeps the release published with no public Production address. Disconnecting an **enabled** custom domain restores the Scalev address. Disconnecting an already disabled custom domain preserves the Scalev address switch. None of these settings changes the Preview address.

Manage domain connections in the dashboard. From the linked CLI directory, you can inspect the resulting public Production URL with `scalev health --env production --json`.

## Monitor an environment

In **Monitoring**, select **Preview** or **Production**. **Overview** shows request volume, the fraction of HTTP responses with a 5xx status, p95 response time, and median and p99 Worker CPU time. Inspect public URL health separately from deployment status. A ready deployment can still have an unreachable domain.

```sh
scalev metrics --env production --range 24h
scalev health --env preview
scalev logs --env production
scalev logs --env production --follow
```

**Server logs** retains redacted 5xx responses, exceptions and explicit console errors, including errors on requests that returned HTTP 200. **Live** streams new requests across all statuses and console levels while connected. Sampling or disconnects can leave gaps. To read request details or console output, use `scalev login --with-logs --business BUSINESS_ID` or a restricted key with `hosted_app:logs:read`. For a failed deployment, use `scalev logs --deployment DEPLOYMENT_ID`.

For write-only credentials and an authenticated server-side CMS example, see [Use server-side secrets in an app](/docs/hosted-app-secrets). To integrate directly with Scalev, start with [List Apps projects](/reference/listhostedapps).
