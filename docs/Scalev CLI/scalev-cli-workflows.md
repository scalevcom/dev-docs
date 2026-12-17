---
title: "Work with Apps, Pages and email"
excerpt: "Choose a project, deploy a private Preview, validate an HTML draft and simulate transactional email delivery."
deprecated: false
hidden: false
metadata:
  robots: index
---
Start with [installation and sign-in](/docs/scalev-cli). Run `scalev auth` to confirm the business. Replace placeholders such as `PROJECT_ID` and `PAGE_ID` with the values from your own results.

| Goal | You need | First read |
| --- | --- | --- |
| Inspect an app | Project ID | `scalev apps list` |
| Edit a page or checkout | Numeric page and display IDs | `scalev pages list` |
| Test a published checkout | Public page unique ID, origin and page API key | `scalev help pages runtime` |
| Check transactional email | Email permissions for the business | `scalev email logs` |

## Take an app from local development to Preview

List projects from any folder. Use the project's `id` to inspect its settings or recent versions.

```sh
scalev apps list
scalev apps get PROJECT_ID
scalev apps versions PROJECT_ID --limit 5
```

Choose how to start based on where your source code lives.

| Your starting point | Next step |
| --- | --- |
| Empty folder | Run `scalev apps setup`. Choose a business, create or select a project, then follow the prompts. |
| Source already on your computer | Run `scalev apps setup` from the project root and review the build settings in `scalev.json`. Use `scalev apps link --project PROJECT_ID` if you already have the configuration. |
| Source in Scalev Git | Run `scalev apps git clone --project PROJECT_ID --directory my-app`, then open `my-app`. |
| Local experiment | Run `scalev apps init --template static` in an empty folder. You can link it later. |

For a starter app, install dependencies and start the local server. Open the URL the CLI prints. Press **Ctrl+C** to stop the server.

```sh
npm install
scalev apps dev
```

Once the folder is linked and you want to upload a build, verify the project and deploy to private Preview.

```sh
scalev apps get
scalev apps deploy --json
scalev apps preview open
```

Save the `deployment_id` from the successful deploy. Check the Preview before you release it. For a failed build, run `scalev apps deployments diagnostics DEPLOYMENT_ID`.

**Production is a separate decision.** After approval, use `scalev apps publish --deployment DEPLOYMENT_ID` for the exact Preview you reviewed. The shortcut `scalev apps deploy --publish` can change Production in the same command. Use it only when you want that behavior.

See [Build an app](/docs/build-an-app) for templates and build settings, [Deploy an app](/docs/deploy-a-hosted-app) for release history and rollback, and the guides for [secrets](/docs/hosted-app-secrets), [files](/docs/store-app-files) and [scheduled jobs](/docs/schedule-background-jobs).

## Edit a landing page or checkout

Pages authoring supports **HTML Mode only**. Builder mode is deprecated. You can work from a separate folder without an Apps project or `scalev.json`.

For a new page, start with `scalev pages setup`. The guided flow prepares local files. For an existing page, list its saved versions, called displays. The newest draft can differ from what buyers see.

```sh
scalev pages list --search launch
scalev pages get PAGE_ID
scalev pages displays list PAGE_ID
scalev pages pull PAGE_ID --display DISPLAY_ID --out draft.html
```

Choose an unused output filename. Edit the HTML, then validate it against the latest saved display you reviewed. Replace `LATEST_ID` with that display's numeric ID.

```sh
scalev pages validate PAGE_ID --html draft.html --if-latest LATEST_ID --json
```

Review warnings and fix errors. When you want to save a new draft, run the following commands. Use the ID from the push result for `NEW_DISPLAY_ID`.

```sh
scalev pages push PAGE_ID --html draft.html --if-latest LATEST_ID --json
scalev pages displays get PAGE_ID NEW_DISPLAY_ID
```

An HTML-only push uses the latest saved settings. If the latest version changed, review the new display before retrying. The check runs before saving and does not lock the page.

When the owner approves publication, run `scalev pages publish PAGE_ID --display NEW_DISPLAY_ID --yes`. Verify `current_page_display_id` with `scalev pages get PAGE_ID` and open the buyer URL. Other actions such as changing a live page's metadata can take effect immediately.

For checkout pages, confirm the store and items before the first save. See [Landing pages with the CLI](/docs/landing-pages-cli) for checkout JSON, tracking, phone verification and runtime requests. A custom phone check can tell you if verification is required. Ask the owner before requesting a code, which may incur a charge.

## Test transactional email

Use `scalev auth whoami` to look up your account email. Use `scalev email` to send and inspect messages on behalf of a business with Apps enabled. You can work from any folder.

```sh
scalev auth login --with-email
scalev auth
scalev email domains list
```

For a simulation, keep the recipient as `delivered@scalev.test`. Direct CLI sends to real recipients can incur delivery charges even when you run the command from a local app folder.

```sh
scalev email send --to delivered@scalev.test --subject "Test receipt" --text "Your order is confirmed." --idempotency-key cli-receipt-test-1
scalev email logs --recipient delivered@scalev.test
```

Use `scalev email logs EMAIL_ID` to inspect one message's timeline. Reuse the same idempotency key for retries of the same message. Choose a new key for an intentionally different send. Acceptance means the request was queued. Check the events to confirm delivery.

| Task | Command |
| --- | --- |
| Read a message body from a file | Add `--html message.html` to `scalev email send` with a recipient and subject. |
| Schedule delivery | Add `--scheduled-at` with a future ISO timestamp. |
| Cancel before dispatch | `scalev email cancel EMAIL_ID` |
| Check a sender domain after configuring DNS | `scalev email domains verify ID` |
| Watch new events in the terminal | `scalev email webhooks listen` |

See [Send transactional email](/docs/send-transactional-email) for verified senders, batch requests, simulation addresses and event forwarding.
