---
title: "CLI to API mapping"
excerpt: "Look up the HTTP method, path and API reference for Apps, Pages, authentication and transactional email commands."
deprecated: false
hidden: false
metadata:
  robots: index
---
Use the [command reference](/docs/scalev-cli-commands) to find flags and arguments. Each row below shows one command that can call the API operation. Select an HTTP request to open the API reference for parameters, bodies and responses. Paths are relative to `https://api.scalev.com`.

A single command can make several requests. Flags can change which endpoint it calls. Use `scalev help apps deploy --json` to inspect all mapped operations for a workflow. For example, `scalev apps deploy` can upload an artifact, start a deployment and poll for completion.

Help and version commands read local data. `scalev update` checks npm. The `skill` commands use bundled files or the public skills repository. Guided setup can sign in and call list or detail routes. Use the dashboard to manage shared Preview codes, view the Apps email inbox and email usage, or manage page folders and dynamic landing pages.

## Accounts and sessions

During `scalev auth login`, the CLI discovers the OAuth endpoints, registers a client and opens the browser for your approval. Session commands use the identity endpoint to read your account and authorized businesses. `scalev auth switch` saves the selection locally. Logout revokes the profile's tokens and removes the saved session.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev auth login` | [`GET /v3/oauth/.well-known/oauth-authorization-server`](/reference/getoauthauthorizationservermetadata) | Get OAuth authorization server metadata |
| `scalev auth login` | [`POST /v3/oauth/register`](/reference/registeroauthclient) | Register an OAuth client |
| `scalev auth login` | [`POST /v3/oauth/token`](/reference/exchangeoauthtoken) | Exchange or refresh OAuth tokens |
| `scalev auth status` | [`GET /v3/me`](/reference/getauthenticatedidentity) | Get authenticated identity |
| `scalev auth logout` | [`POST /v3/oauth/revoke`](/reference/revokeoauthtoken) | Revoke an OAuth access or refresh token |

## App management and usage

Run `scalev apps list` from any folder. Use an app ID from the result or omit it in a linked folder. `scalev apps rename APP_ID --name NAME` uses the same update request. Set `--auto-preview` to `true` or `false`. Changing it also requires deploy permission. Use the Apps dashboard to [delete or restore an app](/docs/manage-apps#delete-or-restore-an-app).

The Git helper requests short-lived credentials automatically for Scalev Git when needed. A connected GitHub repository uses its own authentication. `scalev apps git remote add` also reads the Git source.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev apps list` | [`GET /v3/hosted-apps`](/reference/listhostedapps) | List apps |
| `scalev apps usage` | [`GET /v3/hosted-apps/usage`](/reference/gethostedappsusage) | Read Apps hosting rates, monthly usage and Volt charges |
| `scalev apps get` | [`GET /v3/hosted-apps/{id}`](/reference/gethostedapp) | Read an app |
| `scalev apps create` | [`POST /v3/hosted-apps`](/reference/createhostedapp) | Create an app |
| `scalev apps update` | [`PATCH /v3/hosted-apps/{id}`](/reference/renamehostedapp) | Rename an app or change auto-deploy Preview |
| `scalev apps versions` | [`GET /v3/hosted-apps/{id}/versions`](/reference/listhostedappversions) | List versions |
| `scalev apps git info` | [`GET /v3/hosted-apps/{id}/git`](/reference/gethostedappgitsource) | Read the app's Git remote |
| `scalev apps git clone` | [`POST /v3/hosted-apps/{id}/git/credentials`](/reference/createhostedappgitcredential) | Issue a temporary Git credential |
| `scalev apps env list` | [`GET /v3/hosted-apps/{id}/variables`](/reference/listhostedappvariables) | List readable app variables |
| `scalev apps env set` | [`PUT /v3/hosted-apps/{id}/variables/{name}`](/reference/sethostedappvariable) | Set a shared variable or two environment values |
| `scalev apps env set` | [`PUT /v3/hosted-apps/{id}/variables/{name}/preview`](/reference/sethostedapppreviewvariable) | Update an existing Preview variable |
| `scalev apps env set` | [`PUT /v3/hosted-apps/{id}/variables/{name}/production`](/reference/sethostedappproductionvariable) | Update an existing Production variable |
| `scalev apps env delete` | [`DELETE /v3/hosted-apps/{id}/variables/{name}`](/reference/deletehostedappvariable) | Delete an app variable in both environments |

## Apps secrets and files

Use a linked folder. For `secrets set`, omit `--env` and `--replace` to create a secret. Use `--replace` for both values or `--env preview` or `--env production` for one environment. Secret values come from a hidden prompt or `--stdin`. Set both initial values together or use `--separate`. Deleting a name removes both values. Uploading a file requests an upload grant and transfers the file to Preview. Copying a file to Production is a separate action.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev apps secrets list` | [`GET /v3/hosted-apps/{id}/secrets`](/reference/listhostedappsecrets) | List secret names and configuration status |
| `scalev apps secrets set` | [`POST /v3/hosted-apps/{id}/secrets/{name}`](/reference/createhostedappsecret) | Add a key to Preview and Production |
| `scalev apps secrets set` | [`PUT /v3/hosted-apps/{id}/secrets/{name}/both`](/reference/replacehostedappsecretpair) | Replace both environment values |
| `scalev apps secrets set` | [`PUT /v3/hosted-apps/{id}/secrets/{name}/preview`](/reference/replacehostedapppreviewsecret) | Replace the Preview value |
| `scalev apps secrets set` | [`PUT /v3/hosted-apps/{id}/secrets/{name}/production`](/reference/replacehostedappproductionsecret) | Replace the Production value |
| `scalev apps secrets delete` | [`DELETE /v3/hosted-apps/{id}/secrets/{name}`](/reference/deletehostedappsecret) | Delete a key from Preview and Production |
| `scalev apps files upload` | [`POST /v3/hosted-apps/{id}/file-uploads`](/reference/createhostedappfileupload) | Authorize one file upload to Preview |
| `scalev apps files copy-to-production` | [`POST /v3/hosted-apps/{id}/files/copy-to-production`](/reference/copyhostedappfiletoproduction) | Copy a Preview file to Production |

## Apps builds and deployments

Run these commands in a linked folder. `scalev apps artifacts upload` starts an upload, transfers the ZIP to storage and completes the upload. `scalev apps deploy` runs the upload automatically unless you select `--head` for the default branch, `--commit SHA` for a full commit SHA or `--artifact ID` for a previously uploaded artifact.

Deploy targets private Preview by default. The `preview open`, `preview fetch` and `preview token` commands obtain temporary access. Keep the resulting credentials private.

`scalev apps publish --deployment ID`, `scalev apps rollback --deployment ID` and `scalev apps unpublish` all use the releases endpoint with different actions. A retry can repeat a Production action. Inspect the deployment first. `scalev apps logs --deployment ID` also returns deployment diagnostics.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev apps artifacts upload` | [`POST /v3/hosted-apps/{id}/artifact-uploads`](/reference/createhostedappartifactupload) | Authorize a private artifact upload |
| `scalev apps artifacts upload` | [`POST /v3/hosted-apps/{id}/artifact-uploads/complete`](/reference/completehostedappartifactupload) | Verify and register an uploaded CLI artifact |
| `scalev apps artifacts upload` | [`POST /v3/hosted-apps/{id}/artifacts`](/reference/uploadhostedappartifact) | Upload a CLI artifact |
| `scalev apps deploy` | [`POST /v3/hosted-apps/{id}/deployments`](/reference/deployhostedpreview) | Update Preview |
| `scalev apps deployments get` | [`GET /v3/hosted-apps/{id}/deployments/{deployment_id}`](/reference/gethosteddeployment) | Read a deployment |
| `scalev apps preview` | [`GET /v3/hosted-apps/{id}/preview`](/reference/gethostedpreview) | Read hosted Preview |
| `scalev apps preview open` | [`POST /v3/hosted-apps/{id}/preview-access`](/reference/createhostedpreviewaccess) | Open a private Preview |
| `scalev apps publish` | [`POST /v3/hosted-apps/{id}/releases`](/reference/releasehosteddeployment) | Change Production release |
| `scalev apps deployments diagnostics` | [`GET /v3/hosted-apps/{id}/deployments/{deployment_id}/diagnostics`](/reference/gethosteddeploymentdiagnostics) | Read deployment diagnostics |
| `scalev apps deployments retry` | [`POST /v3/hosted-apps/{id}/deployments/{deployment_id}/retry`](/reference/retryhosteddeployment) | Retry a failed deployment |

## Apps schedules and monitoring

Use `--env preview` or `--env production` for environment-specific operations. `scalev apps schedules resume NAME --env ENV` uses the same schedule update as pause. Use `--page-size` and either `--next-cursor` or `--previous-cursor` for history. Add `--follow` to `apps logs` to create a temporary stream session. The CLI opens the stream for you.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev apps schedules list` | [`GET /v3/hosted-apps/{id}/environments/{env}/schedules`](/reference/listhostedschedules) | List scheduled jobs |
| `scalev apps schedules run` | [`POST /v3/hosted-apps/{id}/environments/{env}/schedules/{name}/runs`](/reference/runhostedschedule) | Run a scheduled job now |
| `scalev apps schedules history` | [`GET /v3/hosted-apps/{id}/environments/{env}/schedules/{name}/runs`](/reference/listhostedscheduleruns) | Read scheduled job history |
| `scalev apps schedules pause` | [`PATCH /v3/hosted-apps/{id}/environments/{env}/schedules/{name}`](/reference/updatehostedschedule) | Pause or resume a scheduled job |
| `scalev apps metrics` | [`GET /v3/hosted-apps/{id}/environments/{env}/metrics`](/reference/gethostedenvironmentmetrics) | Read traffic and Worker CPU |
| `scalev apps health` | [`GET /v3/hosted-apps/{id}/environments/{env}/health`](/reference/gethostedenvironmenthealth) | Read public URL health |
| `scalev apps logs` | [`GET /v3/hosted-apps/{id}/environments/{env}/logs`](/reference/gethostedenvironmentlogs) | Read retained server errors |
| `scalev apps logs` | [`POST /v3/hosted-apps/{id}/environments/{env}/logs/live`](/reference/createhostedenvironmentlivelogsession) | Open a temporary live server log stream |

## Pages and saved displays

Authoring supports HTML Mode only. Builder mode is deprecated. Use numeric IDs for `PAGE` and `DISPLAY`. Add `--simplified` to `pages list` to request the short list. `scalev pages pull PAGE --display DISPLAY --out index.html` reads a display and saves its HTML locally. Push checks the latest display when you supply `--if-latest` and validates the document before it creates a draft. Use `--file FILE` for display settings.

`scalev pages publish PAGE --display DISPLAY --yes` and `scalev pages unpublish PAGE --yes` both update the page with PATCH. Deleting a page or display requires explicit confirmation.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev pages list` | [`GET /v3/pages`](/reference/listlandingpages) | List landing pages |
| `scalev pages list` | [`GET /v3/pages/simplified`](/reference/listlandingpagessimplified) | List simplified landing pages |
| `scalev pages get` | [`GET /v3/pages/{id}`](/reference/getlandingpage) | Get a landing page |
| `scalev pages public` | [`GET /v3/pages/{id}/public`](/reference/getlandingpagepublicview) | Get landing page public view data |
| `scalev pages create` | [`POST /v3/pages`](/reference/createlandingpage) | Create a landing page |
| `scalev pages update` | [`PATCH /v3/pages/{id}`](/reference/updatelandingpage) | Update a landing page |
| `scalev pages delete` | [`DELETE /v3/pages/{id}`](/reference/deletelandingpage) | Delete a landing page |
| `scalev pages tags list` | [`GET /v3/pages/tags`](/reference/listlandingpagetags) | List landing page tags |
| `scalev pages tags set` | [`POST /v3/pages/{id}/update-tags`](/reference/updatelandingpagetags) | Update landing page tags |
| `scalev pages displays list` | [`GET /v3/pages/{page_id}/page-displays`](/reference/listlandingpagedisplays) | List landing page displays |
| `scalev pages displays get` | [`GET /v3/pages/{page_id}/page-displays/{display_id}`](/reference/getlandingpagedisplay) | Get a landing page display |
| `scalev pages displays delete` | [`DELETE /v3/pages/{page_id}/page-displays/{display_id}`](/reference/deletelandingpagedisplay) | Delete a landing page display |
| `scalev pages validate` | [`POST /v3/pages/{page_id}/page-displays/validate`](/reference/validatelandingpagedisplay) | Validate a landing page display |
| `scalev pages push` | [`POST /v3/pages/{page_id}/page-displays`](/reference/createlandingpagedisplay) | Create a landing page display |

## Page phone verification

Use the same saved display for each step. For an unsaved number, replace `--display DISPLAY` with `--file target.json` containing only `custom_phone`. Omit both options to use the current display. First check whether verification is required.

For reverse verification, the number owner follows the private WhatsApp link and sends the prepared message, then checks status again. Alternatively, with the owner’s approval, use `send` to deliver a code. This may use quota or incur a Volt charge. Enter the code in the hidden prompt for `verify`. Use `--stdin` to read only the six-digit code from a private input stream in scripts. Keep codes, links and tokens out of files, shell history and chat.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev pages phone check` | [`POST /v3/pages/{page_id}/custom-phone-verification/check`](/reference/checklandingpagephone) | Check landing page phone verification |
| `scalev pages phone reverse-otp` | [`POST /v3/pages/{page_id}/custom-phone-verification/reverse-otp`](/reference/createlandingpagereverseotp) | Start reverse verification for a page phone |
| `scalev pages phone send` | [`POST /v3/pages/{page_id}/custom-phone-verification/otp`](/reference/sendlandingpageotp) | Send a WhatsApp code to the page phone |
| `scalev pages phone verify` | [`POST /v3/pages/{page_id}/custom-phone-verification/otp/verify`](/reference/verifylandingpageotp) | Verify the WhatsApp code for a page phone |

## Page checkout and public runtime

Append `--origin https://your-page-host` to **every** runtime command and set `SCALEV_PAGE_API_KEY` in the environment. Use the public page unique ID for `UID`. These requests use the page key and origin independently of your business login. To update an intent, supply its UUID and set `SCALEV_CHECKOUT_INTENT_TOKEN` privately. Orders, events and checkout intents are real writes.

For a guest cart, read the first `guest_token` privately with `--json` and set `SCALEV_GUEST_TOKEN` to continue the same cart. Adding an item changes that cart.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev pages runtime locations` | [`GET /v3/pages/{page_unique_id}/locations`](/reference/searchpagepubliclocations) | Search landing page delivery locations |
| `scalev pages runtime provinces` | [`GET /v3/pages/{page_unique_id}/locations/provinces`](/reference/listpagepubliclocationprovinces) | List landing page delivery provinces |
| `scalev pages runtime cities` | [`GET /v3/pages/{page_unique_id}/locations/cities`](/reference/listpagepubliclocationcities) | List landing page delivery cities |
| `scalev pages runtime subdistricts` | [`GET /v3/pages/{page_unique_id}/locations/subdistricts`](/reference/listpagepubliclocationsubdistricts) | List landing page delivery subdistricts |
| `scalev pages runtime postal-codes` | [`GET /v3/pages/{page_unique_id}/locations/{location_id}/postal-codes`](/reference/listpagepubliclocationpostalcodes) | List landing page delivery postal codes |
| `scalev pages runtime cart` | [`GET /v3/pages/{page_unique_id}/cart`](/reference/getpagepubliccart) | Read the guest cart for a landing page |
| `scalev pages runtime cart-add` | [`POST /v3/pages/{page_unique_id}/cart/items`](/reference/addpagepubliccartitem) | Add an item to a landing page guest cart |
| `scalev pages runtime discount` | [`POST /v3/pages/{page_unique_id}/discount-codes/check`](/reference/checkpagepublicdiscountcode) | Check a landing page discount code |
| `scalev pages runtime shipping-options` | [`POST /v3/pages/{page_unique_id}/checkout/shipping-options`](/reference/listpagepubliccheckoutshippingoptions) | List landing page checkout shipping options |
| `scalev pages runtime summary` | [`POST /v3/pages/{page_unique_id}/checkout/summary`](/reference/getpagepubliccheckoutsummary) | Compute a page runtime checkout summary |
| `scalev pages runtime orders` | [`POST /v3/pages/{page_unique_id}/orders`](/reference/createpagepublicorder) | Create a landing page public order |
| `scalev pages runtime meta-events` | [`POST /v3/pages/{page_unique_id}/analytics/meta/events`](/reference/sendpagepublicmetaconversionevent) | Send a landing page Meta Conversion API event |
| `scalev pages runtime tiktok-events` | [`POST /v3/pages/{page_unique_id}/analytics/tiktok/events`](/reference/sendpagepublictiktokconversionevent) | Send a landing page TikTok Events API event |
| `scalev pages runtime snackvideo-events` | [`POST /v3/pages/{page_unique_id}/analytics/snackvideo/events`](/reference/sendpagepublicsnackvideoconversionevent) | Send a landing page SnackVideo event |
| `scalev pages runtime start-intent` | [`POST /v3/pages/{page_unique_id}/checkout-intents`](/reference/createpagecheckoutintent) | Start or resume a page checkout intent |
| `scalev pages runtime update-intent` | [`PATCH /v3/pages/{page_unique_id}/checkout-intents/{checkout_intent_id}`](/reference/updatepagecheckoutintent) | Save a page checkout intent snapshot |

## Store lookups for Pages

Use the numeric store and resource IDs returned by the business API. These reads help you configure checkout items and payment options.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev pages stores list` | [`GET /v3/stores/simplified`](/reference/listbusinessstoressimplified) | List stores in simplified business format |
| `scalev pages stores products` | [`GET /v3/stores/{store_id}/products`](/reference/listbusinessstoreproducts) | List products for a business store |
| `scalev pages stores variant` | [`GET /v3/stores/{store_id}/variants/{variant_id}`](/reference/getbusinessstorevariant) | Get a variant for a business store |
| `scalev pages stores bundles` | [`GET /v3/stores/{store_id}/bundles`](/reference/listbusinessstorebundles) | List bundles for a business store |
| `scalev pages stores bundle` | [`GET /v3/stores/{store_id}/bundles/{bundle_id}`](/reference/getbusinessstorebundle) | Get a bundle for a business store |
| `scalev pages stores bundle-price-option` | [`GET /v3/stores/{store_id}/bundle-price-options/{id}`](/reference/getbusinessstorebundlepriceoption) | Get a bundle price option for a business store |
| `scalev pages stores sales-people` | [`GET /v3/stores/{store_id}/sales-people`](/reference/listbusinessstoresalespeople) | List sales people for a business store |
| `scalev pages stores payment-methods` | [`GET /v3/stores/{store_id}/payment-methods`](/reference/listbusinessstorepaymentmethods) | List enabled payment methods for a business store |
| `scalev pages stores payment-accounts` | [`GET /v3/stores/{store_id}/payment-accounts`](/reference/listbusinessstorepaymentaccounts) | List payment accounts available to a business store |
| `scalev pages stores pages` | [`GET /v3/stores/{store_id}/pages`](/reference/listbusinessstorepages) | List pages for a business store |
| `scalev pages stores product-knowledge` | [`GET /v3/stores/{store_id}/product-knowledge`](/reference/searchbusinessstoreproductknowledge) | Search store-scoped product knowledge |

## Tracking setup for Pages

Use `scalev auth login --with-page-tracking` for tracking management. Google Ads destination IDs are UUIDs. The other resources use numeric IDs. Confirm the target before deleting or disabling anything.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev pages tracking fb-standard-events` | [`GET /v3/fb-standard-events`](/reference/listfacebookstandardevents) | List Facebook standard events |
| `scalev pages tracking tiktok-standard-events` | [`GET /v3/tiktok-standard-events`](/reference/listtiktokstandardevents) | List TikTok standard events |
| `scalev pages tracking kwai-standard-events` | [`GET /v3/kwai-standard-events`](/reference/listkwaistandardevents) | List SnackVideo standard events |
| `scalev pages tracking fb-pixels list` | [`GET /v3/fb-pixels`](/reference/listfacebookpixels) | List Facebook pixels |
| `scalev pages tracking fb-pixels get` | [`GET /v3/fb-pixels/{id}`](/reference/getfacebookpixel) | Get a Facebook pixel |
| `scalev pages tracking fb-pixels create` | [`POST /v3/fb-pixels`](/reference/createfacebookpixel) | Create a Facebook pixel |
| `scalev pages tracking fb-pixels update` | [`PATCH /v3/fb-pixels/{id}`](/reference/updatefacebookpixel) | Update a Facebook pixel |
| `scalev pages tracking fb-pixels delete` | [`DELETE /v3/fb-pixels/{id}`](/reference/deletefacebookpixel) | Delete a Facebook pixel |
| `scalev pages tracking tiktok-pixels list` | [`GET /v3/tiktok-pixels`](/reference/listtiktokpixels) | List TikTok pixels |
| `scalev pages tracking tiktok-pixels get` | [`GET /v3/tiktok-pixels/{id}`](/reference/gettiktokpixel) | Get a TikTok pixel |
| `scalev pages tracking tiktok-pixels create` | [`POST /v3/tiktok-pixels`](/reference/createtiktokpixel) | Create a TikTok pixel |
| `scalev pages tracking tiktok-pixels update` | [`PATCH /v3/tiktok-pixels/{id}`](/reference/updatetiktokpixel) | Update a TikTok pixel |
| `scalev pages tracking tiktok-pixels delete` | [`DELETE /v3/tiktok-pixels/{id}`](/reference/deletetiktokpixel) | Delete a TikTok pixel |
| `scalev pages tracking kwai-pixels list` | [`GET /v3/kwai-pixels`](/reference/listkwaipixels) | List SnackVideo pixels |
| `scalev pages tracking kwai-pixels get` | [`GET /v3/kwai-pixels/{id}`](/reference/getkwaipixel) | Get a SnackVideo pixel |
| `scalev pages tracking kwai-pixels create` | [`POST /v3/kwai-pixels`](/reference/createkwaipixel) | Create a SnackVideo pixel |
| `scalev pages tracking kwai-pixels update` | [`PATCH /v3/kwai-pixels/{id}`](/reference/updatekwaipixel) | Update a SnackVideo pixel |
| `scalev pages tracking kwai-pixels delete` | [`DELETE /v3/kwai-pixels/{id}`](/reference/deletekwaipixel) | Delete a SnackVideo pixel |
| `scalev pages tracking gtm list` | [`GET /v3/gtm`](/reference/listgtmcontainers) | List Google Tag Manager containers |
| `scalev pages tracking gtm get` | [`GET /v3/gtm/{id}`](/reference/getgtmcontainer) | Get a Google Tag Manager container |
| `scalev pages tracking gtm create` | [`POST /v3/gtm`](/reference/creategtmcontainer) | Create a Google Tag Manager container |
| `scalev pages tracking gtm update` | [`PATCH /v3/gtm/{id}`](/reference/updategtmcontainer) | Update a Google Tag Manager container |
| `scalev pages tracking gtm delete` | [`DELETE /v3/gtm/{id}`](/reference/deletegtmcontainer) | Delete a Google Tag Manager container |
| `scalev pages tracking google-ads list` | [`GET /v3/google-ads/destinations`](/reference/listgoogleadsdestinations) | List Google Ads destinations |
| `scalev pages tracking google-ads create` | [`POST /v3/google-ads/destinations`](/reference/creategoogleadsdestination) | Create a Google Ads destination |
| `scalev pages tracking google-ads get` | [`GET /v3/google-ads/destinations/{id}`](/reference/getgoogleadsdestination) | Get a Google Ads destination |
| `scalev pages tracking google-ads update` | [`PATCH /v3/google-ads/destinations/{id}`](/reference/updategoogleadsdestination) | Update a Google Ads destination |
| `scalev pages tracking google-ads disable` | [`DELETE /v3/google-ads/destinations/{id}`](/reference/disablegoogleadsdestination) | Disable a Google Ads destination |
| `scalev pages tracking google-ads validate` | [`POST /v3/google-ads/destinations/{id}/validate`](/reference/validategoogleadsdestination) | Validate Google Ads integration |

## Transactional email

Use `scalev auth login --with-email` for browser authorization. The `--batch` option selects the batch endpoint. For `scalev email logs`, supply a message ID to read one message and its events. The webhook listener polls the event feed. See [transactional email](/docs/send-transactional-email) for delivery and sender verification.

| CLI command | HTTP request | API summary |
| --- | --- | --- |
| `scalev email send` | [`POST /v3/emails`](/reference/sendemail) | Send or schedule a transactional email |
| `scalev email send` | [`POST /v3/emails/batch`](/reference/sendemailbatch) | Submit up to 100 emails atomically |
| `scalev email logs` | [`GET /v3/emails`](/reference/listemails) | List transactional emails from the last 30 days |
| `scalev email logs` | [`GET /v3/emails/{id}`](/reference/getemail) | Get a transactional email and its events |
| `scalev email cancel` | [`POST /v3/emails/{id}/cancel`](/reference/cancelemail) | Cancel a scheduled email |
| `scalev email domains list` | [`GET /v3/email-identities`](/reference/listemailidentities) | List business sender identities shared with Mailev |
| `scalev email domains add` | [`POST /v3/email-identities`](/reference/createemailidentity) | Add a business sender domain |
| `scalev email domains verify` | [`POST /v3/email-identities/{id}/verify`](/reference/verifyemailidentity) | Recheck sender verification and Mailketing DKIM |
| `scalev email webhooks listen` | [`GET /v3/email-events`](/reference/listemailevents) | Read email events in ascending order |
