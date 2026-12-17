---
title: "Scalev CLI command reference"
excerpt: "Find the Scalev API request behind each Apps and Pages command, including checkout, tracking and deployment workflows."
deprecated: false
hidden: false
metadata:
  robots: index
---
See [Scalev CLI](/docs/scalev-cli) for installation, sign-in and updates. Use `scalev auth` to verify the active business before making changes. Add `--json` for scripts. Replace capitalized placeholders with your own values. Brackets indicate optional arguments.

Each row shows the command that issues an HTTP request. Some commands issue several requests. The paths are relative to `https://api.scalev.com`. Apps and Pages use business authorization except where the public page runtime is specified. Pages authoring is for **HTML Mode only**. Builder mode is deprecated.

Some actions require the dashboard. Manage shared Preview codes, view the Apps email inbox and email usage, and manage page folders and dynamic landing pages there. These controls have no public CLI equivalent.

## Sessions and local commands

| CLI command | Request or local action |
| --- | --- |
| `scalev auth login` | Discover OAuth settings, register a client, authorize in the browser and exchange the code for tokens. Interactive business selection uses `GET /v3/me`. |
| `scalev auth status`, `whoami`, `businesses` or `scopes` under `scalev auth` | `GET /v3/me` for the current session. |
| `scalev auth switch BUSINESS_ID` | `GET /v3/me`, then save the selected business locally. |
| `scalev auth logout` | Revoke the profile tokens through the OAuth revocation endpoint and remove the profile. |
| `scalev apps setup` or `scalev pages setup` | Guided sign-in and selection using the corresponding list and detail routes below. |
| `scalev apps link --project ID` | Read project details, save the local link and install the Apps skill. |
| `scalev apps init`, `scalev apps dev` | Create files or run the app locally. |
| `scalev update --check` or `scalev update` | Read npm release information. Only the second command installs an update. |
| `scalev skill list`, `scalev skill install NAME` or `scalev skill update` | Read the public skills repository. The CLI manages installed copies locally. |

## Apps projects and usage

Run `scalev apps list` from any folder. Use a project ID from the result or omit it in a linked folder. `scalev apps rename PROJECT --name NAME` uses the same update request. Set `--auto-preview` to `true` or `false`. Changing it also requires deploy permission. Archive only an unpublished project. Check the returned deployment for completion.

The Git helper requests short-lived credentials automatically for Scalev Git when needed. A connected GitHub repository uses its own authentication. `scalev apps git remote add` also reads the Git source.

| CLI command | HTTP request |
| --- | --- |
| `scalev apps list` | `GET /v3/hosted-apps` |
| `scalev apps create --name NAME` | `POST /v3/hosted-apps` |
| `scalev apps usage [--month YYYY-MM]` | `GET /v3/hosted-apps/usage` |
| `scalev apps get PROJECT` | `GET /v3/hosted-apps/{id}` |
| `scalev apps update PROJECT [--name NAME] [--auto-preview true]` | `PATCH /v3/hosted-apps/{id}` |
| `scalev apps archive PROJECT --yes` | `DELETE /v3/hosted-apps/{id}` |
| `scalev apps git info --project PROJECT` | `GET /v3/hosted-apps/{id}/git` |
| `scalev apps git clone --project PROJECT` | `POST /v3/hosted-apps/{id}/git/credentials` |
| `scalev apps versions PROJECT [--limit N] [--cursor CURSOR]` | `GET /v3/hosted-apps/{id}/versions` |

## Apps secrets and files

Use a linked folder. Secret values come from a hidden prompt or `--stdin`. Set both initial values together or use `--separate`. Deleting a name removes both values. Uploading a file requests an upload grant and transfers the file to Preview. Copying a file to Production is a separate action.

| CLI command | HTTP request |
| --- | --- |
| `scalev apps secrets list` | `GET /v3/hosted-apps/{id}/secrets` |
| `scalev apps secrets set NAME` | `POST /v3/hosted-apps/{id}/secrets/{name}` |
| `scalev apps secrets set NAME --replace` | `PUT /v3/hosted-apps/{id}/secrets/{name}/both` |
| `scalev apps secrets set NAME --env preview` | `PUT /v3/hosted-apps/{id}/secrets/{name}/preview` |
| `scalev apps secrets set NAME --env production` | `PUT /v3/hosted-apps/{id}/secrets/{name}/production` |
| `scalev apps secrets delete NAME --yes` | `DELETE /v3/hosted-apps/{id}/secrets/{name}` |
| `scalev apps files upload PATH` | `POST /v3/hosted-apps/{id}/file-uploads` |
| `scalev apps files copy-to-production KEY` | `POST /v3/hosted-apps/{id}/files/copy-to-production` |

## Apps builds and deployments

Run these commands in a linked folder. `scalev apps artifacts upload` starts an upload, transfers the ZIP to storage and completes the upload. The local loopback profile uses the legacy multipart route. `scalev apps deploy` runs the upload automatically unless you select `--head` for the default branch, `--commit SHA` for a full commit SHA or `--artifact ID` for a previously uploaded artifact.

Deploy targets private Preview by default. `scalev apps publish --deployment ID`, `scalev apps rollback --deployment ID` and `scalev apps unpublish` all use the releases endpoint with different actions. A retry can repeat a Production action. Inspect the deployment first. `scalev apps logs --deployment ID` also returns deployment diagnostics.

| CLI command | HTTP request |
| --- | --- |
| `scalev apps artifacts upload` | `POST /v3/hosted-apps/{id}/artifact-uploads` |
| `scalev apps artifacts upload` | `POST /v3/hosted-apps/{id}/artifact-uploads/complete` |
| `scalev apps artifacts upload --profile local` | `POST /v3/hosted-apps/{id}/artifacts` |
| `scalev apps preview [--draft]` | `GET /v3/hosted-apps/{id}/preview` |
| `scalev apps deploy [--commit SHA]` | `POST /v3/hosted-apps/{id}/deployments` |
| `scalev apps publish --deployment ID` | `POST /v3/hosted-apps/{id}/releases` |
| `scalev apps deployments get ID` | `GET /v3/hosted-apps/{id}/deployments/{deployment_id}` |
| `scalev apps deployments diagnostics ID` | `GET /v3/hosted-apps/{id}/deployments/{deployment_id}/diagnostics` |
| `scalev apps deployments retry ID --yes` | `POST /v3/hosted-apps/{id}/deployments/{deployment_id}/retry` |

## Apps schedules and monitoring

Replace `ENV` with `preview` or `production`. `scalev apps schedules resume NAME --env ENV` uses the same schedule update as pause. Use `--page-size` and either `--next-cursor` or `--previous-cursor` for history. Live logs create a temporary stream session. The CLI opens the stream for you.

| CLI command | HTTP request |
| --- | --- |
| `scalev apps schedules list --env ENV` | `GET /v3/hosted-apps/{id}/environments/{env}/schedules` |
| `scalev apps schedules pause NAME --env ENV` | `PATCH /v3/hosted-apps/{id}/environments/{env}/schedules/{name}` |
| `scalev apps schedules history NAME --env ENV` | `GET /v3/hosted-apps/{id}/environments/{env}/schedules/{name}/runs` |
| `scalev apps schedules run NAME --env ENV` | `POST /v3/hosted-apps/{id}/environments/{env}/schedules/{name}/runs` |
| `scalev apps health --env ENV` | `GET /v3/hosted-apps/{id}/environments/{env}/health` |
| `scalev apps metrics --env ENV` | `GET /v3/hosted-apps/{id}/environments/{env}/metrics` |
| `scalev apps logs --env ENV` | `GET /v3/hosted-apps/{id}/environments/{env}/logs` |
| `scalev apps logs --env ENV --follow` | `POST /v3/hosted-apps/{id}/environments/{env}/logs/live` |

## Pages and saved displays

Use numeric IDs for `PAGE` and `DISPLAY`. `scalev pages pull PAGE --display DISPLAY --out index.html` reads a display and saves its HTML locally. Push checks the latest display when you supply `--if-latest` and validates the document before it creates a draft. Use `--file FILE` for display settings.

`scalev pages publish PAGE --display DISPLAY --yes` and `scalev pages unpublish PAGE --yes` both update the page with PATCH. Deleting a page or display requires explicit confirmation.

| CLI command | HTTP request |
| --- | --- |
| `scalev pages list` | `GET /v3/pages` |
| `scalev pages list --simplified` | `GET /v3/pages/simplified` |
| `scalev pages get PAGE` | `GET /v3/pages/{id}` |
| `scalev pages public PAGE` | `GET /v3/pages/{id}/public` |
| `scalev pages create --file page.json --html index.html` | `POST /v3/pages` |
| `scalev pages update PAGE --file patch.json` | `PATCH /v3/pages/{id}` |
| `scalev pages delete PAGE --yes` | `DELETE /v3/pages/{id}` |
| `scalev pages tags list` | `GET /v3/pages/tags` |
| `scalev pages tags set PAGE --file tags.json` | `POST /v3/pages/{id}/update-tags` |
| `scalev pages displays list PAGE` | `GET /v3/pages/{page_id}/page-displays` |
| `scalev pages displays get PAGE DISPLAY` | `GET /v3/pages/{page_id}/page-displays/{display_id}` |
| `scalev pages validate PAGE --html index.html` | `POST /v3/pages/{page_id}/page-displays/validate` |
| `scalev pages push PAGE --html index.html --if-latest DISPLAY` | `POST /v3/pages/{page_id}/page-displays` |
| `scalev pages displays delete PAGE DISPLAY --yes` | `DELETE /v3/pages/{page_id}/page-displays/{display_id}` |

## Page phone verification

Use the same saved display for each step. For an unsaved number, replace `--display DISPLAY` with `--file target.json` containing only `custom_phone`. Omit both options to use the current display. First check whether verification is required.

For reverse verification, the number owner follows the private WhatsApp link and sends the prepared message, then checks status again. Alternatively, with the owner’s approval, use `send` to deliver a code. This may use quota or incur a Volt charge. Enter the code in the hidden prompt for `verify`. Use `--stdin` to read only the six-digit code from a private input stream in scripts. Keep codes, links and tokens out of files, shell history and chat.

| CLI command | HTTP request |
| --- | --- |
| `scalev pages phone check PAGE --display DISPLAY` | `POST /v3/pages/{page_id}/custom-phone-verification/check` |
| `scalev pages phone reverse-otp PAGE --display DISPLAY --yes` | `POST /v3/pages/{page_id}/custom-phone-verification/reverse-otp` |
| `scalev pages phone send PAGE --display DISPLAY --yes` | `POST /v3/pages/{page_id}/custom-phone-verification/otp` |
| `scalev pages phone verify PAGE --display DISPLAY` | `POST /v3/pages/{page_id}/custom-phone-verification/otp/verify` |

## Page checkout and public runtime

Append `--origin https://your-page-host` to **every** runtime command and set `SCALEV_PAGE_API_KEY` in the environment. Use the public page unique ID for `UID`. These requests use the page key and origin independently of your business login. To update an intent, supply its UUID and set `SCALEV_CHECKOUT_INTENT_TOKEN` privately. Orders, events and checkout intents are real writes.

| CLI command | HTTP request |
| --- | --- |
| `scalev pages runtime locations UID --search TEXT` | `GET /v3/pages/{page_unique_id}/locations` |
| `scalev pages runtime provinces UID` | `GET /v3/pages/{page_unique_id}/locations/provinces` |
| `scalev pages runtime cities UID --province-id ID` | `GET /v3/pages/{page_unique_id}/locations/cities` |
| `scalev pages runtime subdistricts UID --city-id ID` | `GET /v3/pages/{page_unique_id}/locations/subdistricts` |
| `scalev pages runtime postal-codes UID LOCATION` | `GET /v3/pages/{page_unique_id}/locations/{location_id}/postal-codes` |
| `scalev pages runtime discount UID --file FILE` | `POST /v3/pages/{page_unique_id}/discount-codes/check` |
| `scalev pages runtime shipping-options UID --file FILE` | `POST /v3/pages/{page_unique_id}/checkout/shipping-options` |
| `scalev pages runtime summary UID --file FILE` | `POST /v3/pages/{page_unique_id}/checkout/summary` |
| `scalev pages runtime start-intent UID --file FILE --yes` | `POST /v3/pages/{page_unique_id}/checkout-intents` |
| `scalev pages runtime update-intent UID INTENT --file FILE --yes` | `PATCH /v3/pages/{page_unique_id}/checkout-intents/{checkout_intent_id}` |
| `scalev pages runtime orders UID --file FILE --yes` | `POST /v3/pages/{page_unique_id}/orders` |
| `scalev pages runtime meta-events UID --file FILE --yes` | `POST /v3/pages/{page_unique_id}/analytics/meta/events` |
| `scalev pages runtime tiktok-events UID --file FILE --yes` | `POST /v3/pages/{page_unique_id}/analytics/tiktok/events` |
| `scalev pages runtime snackvideo-events UID --file FILE --yes` | `POST /v3/pages/{page_unique_id}/analytics/snackvideo/events` |

## Store lookups for Pages

Use the numeric store and resource IDs returned by the business API. These reads help you configure checkout items and payment options.

| CLI command | HTTP request |
| --- | --- |
| `scalev pages stores list` | `GET /v3/stores/simplified` |
| `scalev pages stores products STORE` | `GET /v3/stores/{store_id}/products` |
| `scalev pages stores variant STORE VARIANT` | `GET /v3/stores/{store_id}/variants/{variant_id}` |
| `scalev pages stores bundles STORE` | `GET /v3/stores/{store_id}/bundles` |
| `scalev pages stores bundle STORE BUNDLE` | `GET /v3/stores/{store_id}/bundles/{bundle_id}` |
| `scalev pages stores bundle-price-option STORE OPTION` | `GET /v3/stores/{store_id}/bundle-price-options/{id}` |
| `scalev pages stores sales-people STORE` | `GET /v3/stores/{store_id}/sales-people` |
| `scalev pages stores payment-methods STORE` | `GET /v3/stores/{store_id}/payment-methods` |
| `scalev pages stores payment-accounts STORE` | `GET /v3/stores/{store_id}/payment-accounts` |
| `scalev pages stores pages STORE` | `GET /v3/stores/{store_id}/pages` |
| `scalev pages stores product-knowledge STORE --search TEXT` | `GET /v3/stores/{store_id}/product-knowledge` |

## Tracking setup for Pages

Use `scalev auth login --with-page-tracking` for tracking management. Google Ads destination IDs are UUIDs. The other resources use numeric IDs. Confirm the target before deleting or disabling anything.

| CLI command | HTTP request |
| --- | --- |
| `scalev pages tracking fb-standard-events` | `GET /v3/fb-standard-events` |
| `scalev pages tracking tiktok-standard-events` | `GET /v3/tiktok-standard-events` |
| `scalev pages tracking kwai-standard-events` | `GET /v3/kwai-standard-events` |
| `scalev pages tracking fb-pixels list` | `GET /v3/fb-pixels` |
| `scalev pages tracking fb-pixels get ID` | `GET /v3/fb-pixels/{id}` |
| `scalev pages tracking fb-pixels create --file FILE` | `POST /v3/fb-pixels` |
| `scalev pages tracking fb-pixels update ID --file FILE` | `PATCH /v3/fb-pixels/{id}` |
| `scalev pages tracking fb-pixels delete ID --yes` | `DELETE /v3/fb-pixels/{id}` |
| `scalev pages tracking tiktok-pixels list` | `GET /v3/tiktok-pixels` |
| `scalev pages tracking tiktok-pixels get ID` | `GET /v3/tiktok-pixels/{id}` |
| `scalev pages tracking tiktok-pixels create --file FILE` | `POST /v3/tiktok-pixels` |
| `scalev pages tracking tiktok-pixels update ID --file FILE` | `PATCH /v3/tiktok-pixels/{id}` |
| `scalev pages tracking tiktok-pixels delete ID --yes` | `DELETE /v3/tiktok-pixels/{id}` |
| `scalev pages tracking kwai-pixels list` | `GET /v3/kwai-pixels` |
| `scalev pages tracking kwai-pixels get ID` | `GET /v3/kwai-pixels/{id}` |
| `scalev pages tracking kwai-pixels create --file FILE` | `POST /v3/kwai-pixels` |
| `scalev pages tracking kwai-pixels update ID --file FILE` | `PATCH /v3/kwai-pixels/{id}` |
| `scalev pages tracking kwai-pixels delete ID --yes` | `DELETE /v3/kwai-pixels/{id}` |
| `scalev pages tracking gtm list` | `GET /v3/gtm` |
| `scalev pages tracking gtm get ID` | `GET /v3/gtm/{id}` |
| `scalev pages tracking gtm create --file FILE` | `POST /v3/gtm` |
| `scalev pages tracking gtm update ID --file FILE` | `PATCH /v3/gtm/{id}` |
| `scalev pages tracking gtm delete ID --yes` | `DELETE /v3/gtm/{id}` |
| `scalev pages tracking google-ads list` | `GET /v3/google-ads/destinations` |
| `scalev pages tracking google-ads get ID` | `GET /v3/google-ads/destinations/{id}` |
| `scalev pages tracking google-ads create --file FILE` | `POST /v3/google-ads/destinations` |
| `scalev pages tracking google-ads update ID --file FILE` | `PATCH /v3/google-ads/destinations/{id}` |
| `scalev pages tracking google-ads disable ID --yes` | `DELETE /v3/google-ads/destinations/{id}` |
| `scalev pages tracking google-ads validate ID` | `POST /v3/google-ads/destinations/{id}/validate` |

## Preview access and guest carts

The CLI also uses the following runtime routes. Preview open, fetch and token commands obtain temporary access as needed. Keep the resulting credentials private. For a cart, supply the page key and `--origin` as above. Read the first `guest_token` privately with `--json` and set `SCALEV_GUEST_TOKEN` to continue the same cart. Adding an item changes that cart.

| CLI command | HTTP request |
| --- | --- |
| `scalev apps preview open` | `POST /v3/hosted-apps/{id}/preview-access` |
| `scalev pages runtime cart UID` | `GET /v3/pages/{page_unique_id}/cart` |
| `scalev pages runtime cart-add UID --file FILE --yes` | `POST /v3/pages/{page_unique_id}/cart/items` |
