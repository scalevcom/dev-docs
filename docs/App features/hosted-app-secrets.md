---
title: "Manage server-side secrets"
excerpt: "Keep credentials out of browser code. Give Preview and Production the values they need and rotate them independently."
deprecated: false
hidden: false
metadata:
  robots: index
---

Use a secret for any credential your app's server code needs, such as an OpenAI API key or a payment provider token. Secrets stay out of your source code, your builds, and the browser. Each secret has a value for Preview and a value for Production, so you can test with a sandbox key while customers use the live one.

## Add a secret

To add a secret in the dashboard, you need [permission to read secret names and write values in both environments](/docs/manage-apps#give-your-team-access).

1. Open **Apps** and choose your app. On the **App** tab, find the **Secrets** section and choose **Tambah secret** (Add secret).
2. Enter a name, such as `OPENAI_API_KEY`. A name starts with a capital letter and uses only capital letters, digits, and underscores, up to 64 characters. Scalev reserves the `SCALEV_` prefix and the names `AI`, `APP`, `ASSETS`, `EMAIL`, `FILES`, and `VIBE_APP`. For an order key, use a name like `ORDER_KEY` and read it as `env.ORDER_KEY` or `this.env.ORDER_KEY` in your server code. Give each secret a name distinct from [Durable Object bindings](/docs/apps-database#scale-with-your-own-durable-objects) like `ROOMS`. A name conflict blocks deployments until you remove the conflicting secret.
3. Choose **Gunakan nilai yang sama** (Use the same value) for one value in both environments, or **Gunakan nilai berbeda** (Use different values) to enter a Preview value and a Production value.
4. Save.

A value can be up to 5 KiB. You can add secrets before your first deployment. After you save, the dashboard shows only the name and whether each environment has a value. Nobody can read a stored value back, through the dashboard, the API, or the CLI.

## Read a secret in your code

Your server code reads each secret as a binding with the same name:

- In a Worker fetch handler, use `env.OPENAI_API_KEY`.
- Inside the `App` Durable Object, use `this.env.OPENAI_API_KEY`.

Read the binding on each request so your app picks up the latest value.

Only server code in hosted Preview and Production can read secret values. Scalev keeps secret values isolated from the private Apps AI draft and browser code.

| Hosted environment | Value available to server code |
| --- | --- |
| Hosted Preview | Preview value |
| Hosted Production | Production value |

Anyone who can deploy server-side code to an environment can use that environment's secrets. Give the **Apps Deploy** permission only to people you trust with those credentials.

[Scheduled handlers](/docs/schedule-background-jobs) receive secrets through `env`. Use test credentials in Preview and keep values out of run output.

## How secrets behave across releases

Each environment keeps its own secrets across builds.

- Publishing and rolling back keep the environment's current values.
- Unpublishing keeps them.
- Moving an app to Sampah keeps both values during the 24-hour recovery window. Permanent deletion removes them.

## Rotate a secret

Choose the pencil icon, **Ganti nilai** (Replace value), next to the secret. Pick **Preview**, **Production**, or **Keduanya** (Both) and enter the new value. The dashboard shows only the environments you can update. A running app can keep using the previous value for a short time after you save.

- **Planned rotation.** Keep the old credential valid at its issuer until a request to the target environment succeeds with the new one, then revoke the old one.
- **Leaked key.** Revoke it with its issuer immediately, then replace it here.

To remove a secret, choose the trash icon, **Hapus secret** (Delete secret). Deleting removes the name from both environments. [How Cloudflare applies binding changes](https://developers.cloudflare.com/workers/runtime-apis/bindings/#making-changes-to-bindings)

## Manage secrets with the CLI

[Install the CLI](/docs/scalev-cli#install-the-cli) and check your version with `scalev --version`.

Log in with secrets access, or use a restricted API key with the scopes listed in the next section:

```sh
scalev auth login --with-secrets
```

From the linked app directory, create separate values for each environment and confirm the name appears in the list.

```sh
scalev apps secrets set OPENAI_API_KEY --separate
scalev apps secrets list --json
```

See [Manage app secrets from the CLI](/docs/scalev-cli-workflows#manage-app-secrets) for replacement and deletion commands.

The CLI hides the values you type. In automation, `--stdin` reads one value from standard input. With `--separate --stdin`, send a JSON object with `preview` and `production` strings. Pipe the value in, so it stays out of command arguments and shell history:

```sh
node -e 'process.stdout.write(process.env.NEW_PREVIEW_KEY)' | scalev apps secrets set OPENAI_API_KEY --env preview --stdin
```

## Manage secrets with the API

| Task | Request | Scope |
| --- | --- | --- |
| List names and status | `GET /v3/hosted-apps/{id}/secrets` | `hosted_app:secrets:read` |
| Create a secret | `POST /v3/hosted-apps/{id}/secrets/{name}` | Both write scopes |
| Replace the Preview value | `PUT /v3/hosted-apps/{id}/secrets/{name}/preview` | `hosted_app:secrets:preview:write` |
| Replace the Production value | `PUT /v3/hosted-apps/{id}/secrets/{name}/production` | `hosted_app:secrets:production:write` |
| Replace both values | `PUT /v3/hosted-apps/{id}/secrets/{name}/both` | Both write scopes |
| Delete a secret | `DELETE /v3/hosted-apps/{id}/secrets/{name}` | Both write scopes |

Send the value as JSON: `shared` for one value applied to both environments, or `preview` and `production` fields. Creating a name that already exists returns `409 secret_exists`. If a response returns `503` with `secret_retry_preview`, `secret_retry_production`, or `secret_retry_both`, send the value again for the environments it names.

For a `400` response, check `error_code`. For `secret_name_reserved`, choose a different name. For `secret_name_unavailable`, use a name distinct from the app’s bindings. For `invalid_secret_name`, follow the [name rules](#add-a-secret).

Use a restricted key with the scopes above. Full-access keys cover all API-key operations. OAuth requires the scopes and the authorizing member's current [Apps permissions](/docs/manage-apps#give-your-team-access).

To [connect your app to Scalev](/docs/use-the-scalev-api-in-apps), open **Secrets** on the app page and choose **Hubungkan Scalev API**. Manage the shared `BUSINESS_API_KEY` through that connection. A manual secret with the same name stays under your control.

The Scalev MCP server provides read-only access to secret names and status. Enter values in the dashboard, the CLI, or the API. [List secret names and status](/reference/listhostedappsecrets)

## Try a cookbook

[Add files and AI summaries to a CMS](/docs/article-cms) to call an external API without sending its key to the browser.
