---
title: "Scalev CLI command reference"
excerpt: "Find the Scalev API request behind each Apps and Pages command, including checkout, tracking and deployment workflows."
deprecated: false
hidden: false
metadata:
  robots: index
---
See [Scalev CLI](/docs/scalev-cli) for installation, sign-in and updates. Use `scalev auth` to verify the active business before making changes. Add `--json` for scripts. Replace capitalized placeholders with your own values. Brackets indicate optional arguments.

Each row pairs one API operation with a command that can invoke it. Some commands use different endpoints depending on your flags. Run `scalev help apps list` for a specific command or `scalev help --all --json` for all command mappings in your installed CLI. The paths are relative to `https://api.scalev.com`. Apps and Pages use business authorization except where the public page runtime is specified. Pages authoring is for **HTML Mode only**. Builder mode is deprecated.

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

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev apps list` | `GET /v3/hosted-apps` | List Apps projects |
| `scalev apps usage [--month YYYY-MM]` | `GET /v3/hosted-apps/usage` | Read monthly Apps hosting usage and Volt charges |
| `scalev apps get [PROJECT]` | `GET /v3/hosted-apps/{id}` | Read an Apps project |
| `scalev apps create [--name NAME]` | `POST /v3/hosted-apps` | Create an Apps project |
| `scalev apps update [PROJECT] [--name NAME] [--auto-preview true\|false]` | `PATCH /v3/hosted-apps/{id}` | Rename an Apps project or change auto-deploy Preview |
| `scalev apps archive [PROJECT] --yes` | `DELETE /v3/hosted-apps/{id}` | Archive an unpublished Apps project |
| `scalev apps versions [PROJECT] [--limit 1-50] [--cursor CURSOR]` | `GET /v3/hosted-apps/{id}/versions` | List versions |
| `scalev apps git info [--project ID]` | `GET /v3/hosted-apps/{id}/git` | Read the project's Git remote |
| `scalev apps git clone --project ID [--directory DIR]` | `POST /v3/hosted-apps/{id}/git/credentials` | Issue a temporary Git credential |

## Apps secrets and files

Use a linked folder. For `secrets set`, omit `--env` and `--replace` to create a secret. Use `--replace` for both values or `--env preview` or `--env production` for one environment. Secret values come from a hidden prompt or `--stdin`. Set both initial values together or use `--separate`. Deleting a name removes both values. Uploading a file requests an upload grant and transfers the file to Preview. Copying a file to Production is a separate action.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev apps secrets list` | `GET /v3/hosted-apps/{id}/secrets` | List secret names and configuration status |
| `scalev apps secrets set NAME [--env preview\|production\|both] [--replace] [--same \| --separate] [--stdin]` | `POST /v3/hosted-apps/{id}/secrets/{name}` | Add a key to Preview and Production |
| `scalev apps secrets set NAME [--env preview\|production\|both] [--replace] [--same \| --separate] [--stdin]` | `PUT /v3/hosted-apps/{id}/secrets/{name}/both` | Replace both environment values |
| `scalev apps secrets set NAME [--env preview\|production\|both] [--replace] [--same \| --separate] [--stdin]` | `PUT /v3/hosted-apps/{id}/secrets/{name}/preview` | Replace the Preview value |
| `scalev apps secrets set NAME [--env preview\|production\|both] [--replace] [--same \| --separate] [--stdin]` | `PUT /v3/hosted-apps/{id}/secrets/{name}/production` | Replace the Production value |
| `scalev apps secrets delete NAME [--yes]` | `DELETE /v3/hosted-apps/{id}/secrets/{name}` | Delete a key from Preview and Production |
| `scalev apps files upload PATH [--content-type MIME]` | `POST /v3/hosted-apps/{id}/file-uploads` | Authorize one file upload to Preview |
| `scalev apps files copy-to-production KEY` | `POST /v3/hosted-apps/{id}/files/copy-to-production` | Copy a Preview file to Production |

## Apps builds and deployments

Run these commands in a linked folder. `scalev apps artifacts upload` starts an upload, transfers the ZIP to storage and completes the upload. The local loopback profile uses the legacy multipart route. `scalev apps deploy` runs the upload automatically unless you select `--head` for the default branch, `--commit SHA` for a full commit SHA or `--artifact ID` for a previously uploaded artifact.

Deploy targets private Preview by default. `scalev apps publish --deployment ID`, `scalev apps rollback --deployment ID` and `scalev apps unpublish` all use the releases endpoint with different actions. A retry can repeat a Production action. Inspect the deployment first. `scalev apps logs --deployment ID` also returns deployment diagnostics.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev apps artifacts upload` | `POST /v3/hosted-apps/{id}/artifact-uploads` | Authorize a private artifact upload |
| `scalev apps artifacts upload` | `POST /v3/hosted-apps/{id}/artifact-uploads/complete` | Verify and register an uploaded CLI artifact |
| `scalev apps artifacts upload` | `POST /v3/hosted-apps/{id}/artifacts` | Upload a CLI artifact |
| `scalev apps deploy [--head \| --commit SHA \| --artifact ID] [--publish] [--idempotency-key KEY]` | `POST /v3/hosted-apps/{id}/deployments` | Update Preview |
| `scalev apps deployments get ID [--project PROJECT]` | `GET /v3/hosted-apps/{id}/deployments/{deployment_id}` | Read a deployment |
| `scalev apps preview [--draft]` | `GET /v3/hosted-apps/{id}/preview` | Read hosted Preview |
| `scalev apps publish --deployment ID [--idempotency-key KEY]` | `POST /v3/hosted-apps/{id}/releases` | Change Production release |
| `scalev apps deployments diagnostics ID [--project PROJECT]` | `GET /v3/hosted-apps/{id}/deployments/{deployment_id}/diagnostics` | Read deployment diagnostics |
| `scalev apps deployments retry ID --yes [--project PROJECT]` | `POST /v3/hosted-apps/{id}/deployments/{deployment_id}/retry` | Retry a failed deployment |

## Apps schedules and monitoring

Replace `ENV` with `preview` or `production`. `scalev apps schedules resume NAME --env ENV` uses the same schedule update as pause. Use `--page-size` and either `--next-cursor` or `--previous-cursor` for history. Add `--follow` to `apps logs` to create a temporary stream session. The CLI opens the stream for you.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev apps schedules list --env preview\|production` | `GET /v3/hosted-apps/{id}/environments/{env}/schedules` | List scheduled jobs |
| `scalev apps schedules run NAME (--env preview\|production \| --local) [--idempotency-key KEY]` | `POST /v3/hosted-apps/{id}/environments/{env}/schedules/{name}/runs` | Run a scheduled job now |
| `scalev apps schedules history NAME --env preview\|production [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/hosted-apps/{id}/environments/{env}/schedules/{name}/runs` | Read scheduled job history |
| `scalev apps schedules pause NAME --env preview\|production` | `PATCH /v3/hosted-apps/{id}/environments/{env}/schedules/{name}` | Pause or resume a scheduled job |
| `scalev apps metrics --env preview\|production [--range RANGE]` | `GET /v3/hosted-apps/{id}/environments/{env}/metrics` | Read traffic and Worker CPU |
| `scalev apps health --env preview\|production` | `GET /v3/hosted-apps/{id}/environments/{env}/health` | Read public URL health |
| `scalev apps logs (--env preview\|production [--follow] [--severity LEVEL] [--status CODE] [--q TEXT] [--from TIME] [--to TIME] [--range RANGE] [--cursor CURSOR] \| --deployment ID)` | `GET /v3/hosted-apps/{id}/environments/{env}/logs` | Read retained server errors |
| `scalev apps logs (--env preview\|production [--follow] [--severity LEVEL] [--status CODE] [--q TEXT] [--from TIME] [--to TIME] [--range RANGE] [--cursor CURSOR] \| --deployment ID)` | `POST /v3/hosted-apps/{id}/environments/{env}/logs/live` | Open a temporary live server log stream |

## Pages and saved displays

Use numeric IDs for `PAGE` and `DISPLAY`. Add `--simplified` to `pages list` to request the short list. `scalev pages pull PAGE --display DISPLAY --out index.html` reads a display and saves its HTML locally. Push checks the latest display when you supply `--if-latest` and validates the document before it creates a draft. Use `--file FILE` for display settings.

`scalev pages publish PAGE --display DISPLAY --yes` and `scalev pages unpublish PAGE --yes` both update the page with PATCH. Deleting a page or display requires explicit confirmation.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev pages list [--simplified] [--search TEXT] [--store-id ID] [--tags A,B] [--created-by ID] [--is-pinned true\|false] [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/pages` | List landing pages |
| `scalev pages list [--simplified] [--search TEXT] [--store-id ID] [--tags A,B] [--created-by ID] [--is-pinned true\|false] [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/pages/simplified` | List simplified landing pages |
| `scalev pages get PAGE` | `GET /v3/pages/{id}` | Get a landing page |
| `scalev pages public PAGE` | `GET /v3/pages/{id}/public` | Get landing page public view data |
| `scalev pages create (--name NAME --slug SLUG --html FILE \| --file PAGE.json [--html FILE]) [--yes]` | `POST /v3/pages` | Create a landing page |
| `scalev pages update PAGE --file PATCH.json [--yes]` | `PATCH /v3/pages/{id}` | Update a landing page |
| `scalev pages delete PAGE --yes` | `DELETE /v3/pages/{id}` | Delete a landing page |
| `scalev pages tags list` | `GET /v3/pages/tags` | List landing page tags |
| `scalev pages tags set PAGE --file TAGS.json` | `POST /v3/pages/{id}/update-tags` | Update landing page tags |
| `scalev pages displays list PAGE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/pages/{page_id}/page-displays` | List landing page displays |
| `scalev pages displays get PAGE DISPLAY` | `GET /v3/pages/{page_id}/page-displays/{display_id}` | Get a landing page display |
| `scalev pages displays delete PAGE DISPLAY --yes` | `DELETE /v3/pages/{page_id}/page-displays/{display_id}` | Delete a landing page display |
| `scalev pages validate PAGE [--html FILE] [--file DISPLAY.json] [--if-latest DISPLAY]` | `POST /v3/pages/{page_id}/page-displays/validate` | Validate a landing page display |
| `scalev pages push PAGE [--html FILE] [--file DISPLAY.json] [--if-latest DISPLAY]` | `POST /v3/pages/{page_id}/page-displays` | Create a landing page display |

## Page phone verification

Use the same saved display for each step. For an unsaved number, replace `--display DISPLAY` with `--file target.json` containing only `custom_phone`. Omit both options to use the current display. First check whether verification is required.

For reverse verification, the number owner follows the private WhatsApp link and sends the prepared message, then checks status again. Alternatively, with the owner’s approval, use `send` to deliver a code. This may use quota or incur a Volt charge. Enter the code in the hidden prompt for `verify`. Use `--stdin` to read only the six-digit code from a private input stream in scripts. Keep codes, links and tokens out of files, shell history and chat.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev pages phone check PAGE [--display DISPLAY \| --file TARGET.json]` | `POST /v3/pages/{page_id}/custom-phone-verification/check` | Check landing page phone verification |
| `scalev pages phone reverse-otp PAGE [--display DISPLAY \| --file TARGET.json] --yes` | `POST /v3/pages/{page_id}/custom-phone-verification/reverse-otp` | Start reverse verification for a page phone |
| `scalev pages phone send PAGE [--display DISPLAY \| --file TARGET.json] --yes` | `POST /v3/pages/{page_id}/custom-phone-verification/otp` | Send a WhatsApp code to the page phone |
| `scalev pages phone verify PAGE [--display DISPLAY \| --file TARGET.json] [--stdin]` | `POST /v3/pages/{page_id}/custom-phone-verification/otp/verify` | Verify the WhatsApp code for a page phone |

## Page checkout and public runtime

Append `--origin https://your-page-host` to **every** runtime command and set `SCALEV_PAGE_API_KEY` in the environment. Use the public page unique ID for `UID`. These requests use the page key and origin independently of your business login. To update an intent, supply its UUID and set `SCALEV_CHECKOUT_INTENT_TOKEN` privately. Orders, events and checkout intents are real writes.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev pages runtime locations UID --origin URL [--search TEXT] [--page-size N]` | `GET /v3/pages/{page_unique_id}/locations` | Search landing page delivery locations |
| `scalev pages runtime provinces UID --origin URL [--search TEXT]` | `GET /v3/pages/{page_unique_id}/locations/provinces` | List landing page delivery provinces |
| `scalev pages runtime cities UID --origin URL [--province-id ID] [--search TEXT]` | `GET /v3/pages/{page_unique_id}/locations/cities` | List landing page delivery cities |
| `scalev pages runtime subdistricts UID --origin URL [--city-id ID] [--search TEXT]` | `GET /v3/pages/{page_unique_id}/locations/subdistricts` | List landing page delivery subdistricts |
| `scalev pages runtime postal-codes UID LOCATION --origin URL [--search TEXT]` | `GET /v3/pages/{page_unique_id}/locations/{location_id}/postal-codes` | List landing page delivery postal codes |
| `scalev pages runtime discount UID --origin URL --file FILE` | `POST /v3/pages/{page_unique_id}/discount-codes/check` | Check a landing page discount code |
| `scalev pages runtime shipping-options UID --origin URL --file FILE` | `POST /v3/pages/{page_unique_id}/checkout/shipping-options` | List landing page checkout shipping options |
| `scalev pages runtime summary UID --origin URL --file FILE` | `POST /v3/pages/{page_unique_id}/checkout/summary` | Compute a page runtime checkout summary |
| `scalev pages runtime orders UID --origin URL --file FILE --yes` | `POST /v3/pages/{page_unique_id}/orders` | Create a landing page public order |
| `scalev pages runtime meta-events UID --origin URL --file FILE --yes` | `POST /v3/pages/{page_unique_id}/analytics/meta/events` | Send a landing page Meta Conversion API event |
| `scalev pages runtime tiktok-events UID --origin URL --file FILE --yes` | `POST /v3/pages/{page_unique_id}/analytics/tiktok/events` | Send a landing page TikTok Events API event |
| `scalev pages runtime snackvideo-events UID --origin URL --file FILE --yes` | `POST /v3/pages/{page_unique_id}/analytics/snackvideo/events` | Send a landing page SnackVideo event |
| `scalev pages runtime start-intent UID --origin URL --file FILE --yes` | `POST /v3/pages/{page_unique_id}/checkout-intents` | Start or resume a page checkout intent |
| `scalev pages runtime update-intent UID INTENT --origin URL --file FILE --yes` | `PATCH /v3/pages/{page_unique_id}/checkout-intents/{checkout_intent_id}` | Save a page checkout intent snapshot |

## Store lookups for Pages

Use the numeric store and resource IDs returned by the business API. These reads help you configure checkout items and payment options.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev pages stores list [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/stores/simplified` | List stores in simplified business format |
| `scalev pages stores products STORE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/stores/{store_id}/products` | List products for a business store |
| `scalev pages stores variant STORE VARIANT` | `GET /v3/stores/{store_id}/variants/{variant_id}` | Get a variant for a business store |
| `scalev pages stores bundles STORE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--owner-filter self]` | `GET /v3/stores/{store_id}/bundles` | List bundles for a business store |
| `scalev pages stores bundle STORE BUNDLE` | `GET /v3/stores/{store_id}/bundles/{bundle_id}` | Get a bundle for a business store |
| `scalev pages stores bundle-price-option STORE OPTION` | `GET /v3/stores/{store_id}/bundle-price-options/{id}` | Get a bundle price option for a business store |
| `scalev pages stores sales-people STORE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/stores/{store_id}/sales-people` | List sales people for a business store |
| `scalev pages stores payment-methods STORE` | `GET /v3/stores/{store_id}/payment-methods` | List enabled payment methods for a business store |
| `scalev pages stores payment-accounts STORE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/stores/{store_id}/payment-accounts` | List payment accounts available to a business store |
| `scalev pages stores pages STORE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/stores/{store_id}/pages` | List pages for a business store |
| `scalev pages stores product-knowledge STORE --search TEXT [--product-id ID] [--variant-id ID] [--limit N]` | `GET /v3/stores/{store_id}/product-knowledge` | Search store-scoped product knowledge |

## Tracking setup for Pages

Use `scalev auth login --with-page-tracking` for tracking management. Google Ads destination IDs are UUIDs. The other resources use numeric IDs. Confirm the target before deleting or disabling anything.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev pages tracking fb-standard-events [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/fb-standard-events` | List Facebook standard events |
| `scalev pages tracking tiktok-standard-events [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | `GET /v3/tiktok-standard-events` | List TikTok standard events |
| `scalev pages tracking kwai-standard-events [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--type client\|server]` | `GET /v3/kwai-standard-events` | List SnackVideo standard events |
| `scalev pages tracking fb-pixels list [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--search TEXT]` | `GET /v3/fb-pixels` | List Facebook pixels |
| `scalev pages tracking fb-pixels get ID` | `GET /v3/fb-pixels/{id}` | Get a Facebook pixel |
| `scalev pages tracking fb-pixels create --file FILE` | `POST /v3/fb-pixels` | Create a Facebook pixel |
| `scalev pages tracking fb-pixels update ID --file FILE` | `PATCH /v3/fb-pixels/{id}` | Update a Facebook pixel |
| `scalev pages tracking fb-pixels delete ID --yes` | `DELETE /v3/fb-pixels/{id}` | Delete a Facebook pixel |
| `scalev pages tracking tiktok-pixels list [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--search TEXT]` | `GET /v3/tiktok-pixels` | List TikTok pixels |
| `scalev pages tracking tiktok-pixels get ID` | `GET /v3/tiktok-pixels/{id}` | Get a TikTok pixel |
| `scalev pages tracking tiktok-pixels create --file FILE` | `POST /v3/tiktok-pixels` | Create a TikTok pixel |
| `scalev pages tracking tiktok-pixels update ID --file FILE` | `PATCH /v3/tiktok-pixels/{id}` | Update a TikTok pixel |
| `scalev pages tracking tiktok-pixels delete ID --yes` | `DELETE /v3/tiktok-pixels/{id}` | Delete a TikTok pixel |
| `scalev pages tracking kwai-pixels list [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--type client\|server]` | `GET /v3/kwai-pixels` | List SnackVideo pixels |
| `scalev pages tracking kwai-pixels get ID` | `GET /v3/kwai-pixels/{id}` | Get a SnackVideo pixel |
| `scalev pages tracking kwai-pixels create --file FILE` | `POST /v3/kwai-pixels` | Create a SnackVideo pixel |
| `scalev pages tracking kwai-pixels update ID --file FILE` | `PATCH /v3/kwai-pixels/{id}` | Update a SnackVideo pixel |
| `scalev pages tracking kwai-pixels delete ID --yes` | `DELETE /v3/kwai-pixels/{id}` | Delete a SnackVideo pixel |
| `scalev pages tracking gtm list [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--search TEXT]` | `GET /v3/gtm` | List Google Tag Manager containers |
| `scalev pages tracking gtm get ID` | `GET /v3/gtm/{id}` | Get a Google Tag Manager container |
| `scalev pages tracking gtm create --file FILE` | `POST /v3/gtm` | Create a Google Tag Manager container |
| `scalev pages tracking gtm update ID --file FILE` | `PATCH /v3/gtm/{id}` | Update a Google Tag Manager container |
| `scalev pages tracking gtm delete ID --yes` | `DELETE /v3/gtm/{id}` | Delete a Google Tag Manager container |
| `scalev pages tracking google-ads list` | `GET /v3/google-ads/destinations` | List Google Ads destinations |
| `scalev pages tracking google-ads create --file FILE` | `POST /v3/google-ads/destinations` | Create a Google Ads destination |
| `scalev pages tracking google-ads get DESTINATION` | `GET /v3/google-ads/destinations/{id}` | Get a Google Ads destination |
| `scalev pages tracking google-ads update DESTINATION --file FILE` | `PATCH /v3/google-ads/destinations/{id}` | Update a Google Ads destination |
| `scalev pages tracking google-ads disable DESTINATION --yes` | `DELETE /v3/google-ads/destinations/{id}` | Disable a Google Ads destination |
| `scalev pages tracking google-ads validate DESTINATION [--file FILE]` | `POST /v3/google-ads/destinations/{id}/validate` | Validate Google Ads integration |

## Preview access and guest carts

The CLI also uses the following runtime routes. Preview open, fetch and token commands obtain temporary access as needed. Keep the resulting credentials private. For a cart, supply the page key and `--origin` as above. Read the first `guest_token` privately with `--json` and set `SCALEV_GUEST_TOKEN` to continue the same cart. Adding an item changes that cart.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev apps preview open [PATH] [--no-browser]` | `POST /v3/hosted-apps/{id}/preview-access` | Open a private Preview |
| `scalev pages runtime cart UID --origin URL` | `GET /v3/pages/{page_unique_id}/cart` | Read the guest cart for a landing page |
| `scalev pages runtime cart-add UID --origin URL --file FILE --yes` | `POST /v3/pages/{page_unique_id}/cart/items` | Add an item to a landing page guest cart |
