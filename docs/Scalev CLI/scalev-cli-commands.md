---
title: "Command reference"
excerpt: "Find the syntax, options and purpose of each Scalev CLI command, including local commands and agent skills."
deprecated: false
hidden: false
metadata:
  robots: index
---
Use `scalev help GROUP COMMAND` for details on your installed version. For example, `scalev help apps deploy` describes a deployment without starting one. See [CLI to API mapping](/docs/scalev-cli-reference) for HTTP requests and request bodies.

- Replace uppercase placeholders such as `PAGE` or `FILE` with your own values. Omit the brackets around optional arguments. A vertical bar separates alternatives.
- Run `scalev` for the welcome guide, `scalev auth` for session status and `scalev --version` for the installed version.
- Use `--json` for structured output where supported. Use `--profile NAME` for a saved session or `--business ID` to target one connected business on a business request. Follow the [automation guide](/docs/scalev-cli-automation) for CI and page runtime credentials.
- Commands such as `apps deploy` and `pages push` can write changes without `--yes`. Check the target and permissions first.

Jump to [Apps](#app-management-and-usage), [Pages](#pages-and-saved-displays), [auth](#accounts-and-sessions), [email](#transactional-email) or [skill](#agent-skills).

## General commands

| Command and options | What it does |
| --- | --- |
| `scalev help [GROUP [COMMAND ...]] [--all] [--json]` | List command groups or inspect a specific command. |
| `scalev version [--json]` | Show the installed CLI version. |
| `scalev update [--check] [--json]` | Upgrade this global npm or pnpm installation. |

## Accounts and sessions

| Command and options | What it does |
| --- | --- |
| `scalev auth login [--profile NAME] [--business ID] [--with-page-tracking] [--with-email] [--with-logs] [--with-secrets] [--no-open]` | Sign in for Apps and Pages and choose a business. |
| `scalev auth status` | Show the current account, email, profile and business. |
| `scalev auth whoami` | Show the current account, email, profile and business. |
| `scalev auth businesses` | List authorized businesses. An asterisk marks the active one. |
| `scalev auth switch [ID\|@username\|NAME]` | Select an authorized business for this profile. |
| `scalev auth scopes` | List the active business permissions. |
| `scalev auth logout [--profile NAME]` | Revoke the profile tokens and remove the local session. |

## App management and usage

| Command and options | What it does |
| --- | --- |
| `scalev apps setup` | Sign in, select or create an app and install the Apps skill. |
| `scalev apps list` | List apps |
| `scalev apps usage [--month YYYY-MM]` | Read Apps hosting rates, monthly usage and Volt charges |
| `scalev apps get [APP_ID]` | Read an app |
| `scalev apps create [--name NAME]` | Create an app |
| `scalev apps link [--app ID]` | Link this folder to an existing app and install the Apps skill. |
| `scalev apps update [APP_ID] [--name NAME] [--auto-preview true\|false]` | Rename an app or change auto-deploy Preview |
| `scalev apps rename [APP_ID] --name NAME` | Rename an app. |
| `scalev apps versions [APP_ID] [--limit 1-50] [--cursor CURSOR]` | List versions |
| `scalev apps init [--template static\|sqlite\|durable-objects]` | Initialize a local app and install the Apps skill. |
| `scalev apps dev` | Run the linked source locally. |
| `scalev apps git clone --app ID [--directory DIR]` | Clone app source and install the Apps skill. |
| `scalev apps git info [--app ID]` | Read the app's Git remote |
| `scalev apps git remote add [--app ID]` | Add the app remote to a local Git repository. |
| `scalev apps env list [--app ID]` | List readable app variables |
| `scalev apps env set NAME VALUE [--app ID] [--kind text\|store\|variant] [--env preview\|production\|both] [--revision UUID]` | Set a readable variable. Use apps secrets for credentials. |
| `scalev apps env delete NAME [--app ID] [--yes]` | Delete an app variable in both environments |

## Apps builds and deployments

| Command and options | What it does |
| --- | --- |
| `scalev apps artifacts upload` | Build and upload an artifact without deploying. |
| `scalev apps deploy [--head \| --commit SHA \| --artifact ID] [--publish] [--idempotency-key KEY]` | Deploy to private Preview. Add --publish to release to Production. |
| `scalev apps preview [--draft]` | Read hosted Preview |
| `scalev apps preview open [PATH] [--no-browser]` | Open a private Preview |
| `scalev apps preview fetch PATH [--method METHOD] [--data DATA\|@FILE] [--header HEADER] [--include] [--fail]` | Make an authenticated request to private Preview. |
| `scalev apps preview token` | Obtain temporary Preview access. |
| `scalev apps publish --deployment ID [--idempotency-key KEY]` | Publish the selected Preview deployment to Production. |
| `scalev apps rollback --deployment ID [--idempotency-key KEY]` | Restore a previous Production deployment. |
| `scalev apps unpublish [--idempotency-key KEY]` | Take the Production release offline. |
| `scalev apps deployments get ID [--app APP_ID]` | Read a deployment |
| `scalev apps deployments diagnostics ID [--app APP_ID]` | Read deployment diagnostics |
| `scalev apps deployments retry ID --yes [--app APP_ID]` | Retry a failed deployment |

## Apps secrets and files

| Command and options | What it does |
| --- | --- |
| `scalev apps secrets list` | List secret names and configuration status |
| `scalev apps secrets set NAME [--env preview\|production\|both] [--replace] [--same \| --separate] [--stdin]` | Add a secret or replace values in one or both environments. |
| `scalev apps secrets delete NAME [--yes]` | Delete a key from Preview and Production |
| `scalev apps files upload PATH [--content-type MIME]` | Upload one file to Preview. |
| `scalev apps files copy-to-production KEY` | Copy a Preview file to Production |

## Apps schedules and monitoring

| Command and options | What it does |
| --- | --- |
| `scalev apps schedules list --env preview\|production` | List scheduled jobs |
| `scalev apps schedules run NAME (--env preview\|production \| --local) [--idempotency-key KEY]` | Run a scheduled job now |
| `scalev apps schedules history NAME --env preview\|production [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | Read scheduled job history |
| `scalev apps schedules pause NAME --env preview\|production` | Pause a scheduled job. |
| `scalev apps schedules resume NAME --env preview\|production` | Resume a scheduled job. |
| `scalev apps metrics --env preview\|production [--range RANGE]` | Read traffic and Worker CPU |
| `scalev apps health --env preview\|production` | Read public URL health |
| `scalev apps logs (--env preview\|production [--follow] [--severity LEVEL] [--status CODE] [--q TEXT] [--from TIME] [--to TIME] [--range RANGE] [--cursor CURSOR] \| --deployment ID)` | Read retained logs, follow live requests or inspect a deployment. |

## Pages and saved displays

| Command and options | What it does |
| --- | --- |
| `scalev pages setup` | Sign in, install the Pages skill and start or open an HTML Mode page. |
| `scalev pages list [--simplified] [--search TEXT] [--store-id ID] [--tags A,B] [--created-by ID] [--is-pinned true\|false] [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | List landing pages |
| `scalev pages get PAGE` | Get a landing page |
| `scalev pages public PAGE` | Get landing page public view data |
| `scalev pages create (--name NAME --slug SLUG --html FILE \| --file PAGE.json [--html FILE]) [--yes]` | Create a landing page |
| `scalev pages update PAGE --file PATCH.json [--yes]` | Update a landing page |
| `scalev pages delete PAGE --yes` | Delete a landing page |
| `scalev pages tags list` | List landing page tags |
| `scalev pages tags set PAGE --file TAGS.json` | Update landing page tags |
| `scalev pages displays list PAGE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | List landing page displays |
| `scalev pages displays get PAGE DISPLAY` | Get a landing page display |
| `scalev pages displays delete PAGE DISPLAY --yes` | Delete a landing page display |
| `scalev pages pull PAGE --display DISPLAY --out FILE` | Save the selected display HTML to a local file. |
| `scalev pages validate PAGE [--html FILE] [--file DISPLAY.json] [--if-latest DISPLAY]` | Validate a landing page display |
| `scalev pages displays validate PAGE [--html FILE] [--file DISPLAY.json] [--if-latest DISPLAY]` | Validate a landing page display |
| `scalev pages push PAGE [--html FILE] [--file DISPLAY.json] [--if-latest DISPLAY]` | Validate and save an HTML Mode draft without publishing. |
| `scalev pages displays create PAGE [--html FILE] [--file DISPLAY.json] [--if-latest DISPLAY]` | Validate and save an HTML Mode draft without publishing. |
| `scalev pages publish PAGE --display DISPLAY --yes` | Publish the selected display. |
| `scalev pages unpublish PAGE --yes` | Unpublish the page. |

## Page phone verification

| Command and options | What it does |
| --- | --- |
| `scalev pages phone check PAGE [--display DISPLAY \| --file TARGET.json]` | Check landing page phone verification |
| `scalev pages phone reverse-otp PAGE [--display DISPLAY \| --file TARGET.json] --yes` | Start reverse verification for a page phone |
| `scalev pages phone send PAGE [--display DISPLAY \| --file TARGET.json] --yes` | Send a WhatsApp code to the page phone |
| `scalev pages phone verify PAGE [--display DISPLAY \| --file TARGET.json] [--stdin]` | Verify the WhatsApp code for a page phone |

## Store lookups for Pages

| Command and options | What it does |
| --- | --- |
| `scalev pages stores list [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | List stores in simplified business format |
| `scalev pages stores products STORE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | List products for a business store |
| `scalev pages stores variant STORE VARIANT` | Get a variant for a business store |
| `scalev pages stores bundles STORE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--owner-filter self]` | List bundles for a business store |
| `scalev pages stores bundle STORE BUNDLE` | Get a bundle for a business store |
| `scalev pages stores bundle-price-option STORE OPTION` | Get a bundle price option for a business store |
| `scalev pages stores sales-people STORE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | List sales people for a business store |
| `scalev pages stores payment-methods STORE` | List enabled payment methods for a business store |
| `scalev pages stores payment-accounts STORE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | List payment accounts available to a business store |
| `scalev pages stores pages STORE [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | List pages for a business store |
| `scalev pages stores product-knowledge STORE --search TEXT [--product-id ID] [--variant-id ID] [--limit N]` | Search store-scoped product knowledge |

## Tracking setup for Pages

| Command and options | What it does |
| --- | --- |
| `scalev pages tracking fb-standard-events [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | List Facebook standard events |
| `scalev pages tracking tiktok-standard-events [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN]` | List TikTok standard events |
| `scalev pages tracking kwai-standard-events [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--type client\|server]` | List SnackVideo standard events |
| `scalev pages tracking fb-pixels list [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--search TEXT]` | List Facebook pixels |
| `scalev pages tracking fb-pixels get ID` | Get a Facebook pixel |
| `scalev pages tracking fb-pixels create --file FILE` | Create a Facebook pixel |
| `scalev pages tracking fb-pixels update ID --file FILE` | Update a Facebook pixel |
| `scalev pages tracking fb-pixels delete ID --yes` | Delete a Facebook pixel |
| `scalev pages tracking tiktok-pixels list [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--search TEXT]` | List TikTok pixels |
| `scalev pages tracking tiktok-pixels get ID` | Get a TikTok pixel |
| `scalev pages tracking tiktok-pixels create --file FILE` | Create a TikTok pixel |
| `scalev pages tracking tiktok-pixels update ID --file FILE` | Update a TikTok pixel |
| `scalev pages tracking tiktok-pixels delete ID --yes` | Delete a TikTok pixel |
| `scalev pages tracking kwai-pixels list [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--type client\|server]` | List SnackVideo pixels |
| `scalev pages tracking kwai-pixels get ID` | Get a SnackVideo pixel |
| `scalev pages tracking kwai-pixels create --file FILE` | Create a SnackVideo pixel |
| `scalev pages tracking kwai-pixels update ID --file FILE` | Update a SnackVideo pixel |
| `scalev pages tracking kwai-pixels delete ID --yes` | Delete a SnackVideo pixel |
| `scalev pages tracking gtm list [--page-size N] [--next-cursor TOKEN \| --previous-cursor TOKEN] [--search TEXT]` | List Google Tag Manager containers |
| `scalev pages tracking gtm get ID` | Get a Google Tag Manager container |
| `scalev pages tracking gtm create --file FILE` | Create a Google Tag Manager container |
| `scalev pages tracking gtm update ID --file FILE` | Update a Google Tag Manager container |
| `scalev pages tracking gtm delete ID --yes` | Delete a Google Tag Manager container |
| `scalev pages tracking google-ads list` | List Google Ads destinations |
| `scalev pages tracking google-ads create --file FILE` | Create a Google Ads destination |
| `scalev pages tracking google-ads get DESTINATION` | Get a Google Ads destination |
| `scalev pages tracking google-ads update DESTINATION --file FILE` | Update a Google Ads destination |
| `scalev pages tracking google-ads disable DESTINATION --yes` | Disable a Google Ads destination |
| `scalev pages tracking google-ads validate DESTINATION [--file FILE]` | Validate Google Ads integration |

## Page checkout and public runtime

| Command and options | What it does |
| --- | --- |
| `scalev pages runtime locations UID --origin URL [--search TEXT] [--page-size N]` | Search landing page delivery locations |
| `scalev pages runtime provinces UID --origin URL [--search TEXT]` | List landing page delivery provinces |
| `scalev pages runtime cities UID --origin URL [--province-id ID] [--search TEXT]` | List landing page delivery cities |
| `scalev pages runtime subdistricts UID --origin URL [--city-id ID] [--search TEXT]` | List landing page delivery subdistricts |
| `scalev pages runtime postal-codes UID LOCATION --origin URL [--search TEXT]` | List landing page delivery postal codes |
| `scalev pages runtime cart UID --origin URL` | Read the guest cart for a landing page |
| `scalev pages runtime cart-add UID --origin URL --file FILE --yes` | Add an item to a landing page guest cart |
| `scalev pages runtime discount UID --origin URL --file FILE` | Check a landing page discount code |
| `scalev pages runtime shipping-options UID --origin URL --file FILE` | List landing page checkout shipping options |
| `scalev pages runtime summary UID --origin URL --file FILE` | Compute a page runtime checkout summary |
| `scalev pages runtime orders UID --origin URL --file FILE --yes` | Create a landing page public order |
| `scalev pages runtime meta-events UID --origin URL --file FILE --yes` | Send a landing page Meta Conversion API event |
| `scalev pages runtime tiktok-events UID --origin URL --file FILE --yes` | Send a landing page TikTok Events API event |
| `scalev pages runtime snackvideo-events UID --origin URL --file FILE --yes` | Send a landing page SnackVideo event |
| `scalev pages runtime start-intent UID --origin URL --file FILE --yes` | Start or resume a page checkout intent |
| `scalev pages runtime update-intent UID INTENT --origin URL --file FILE --yes` | Save a page checkout intent snapshot |

## Transactional email

| Command and options | What it does |
| --- | --- |
| `scalev email send (--to ADDRESS --subject SUBJECT [--text TEXT] [--html FILE] [--from SENDER] [--reply-to ADDRESS] [--scheduled-at ISO] \| --batch FILE) [--idempotency-key KEY]` | Send or schedule a transactional email |
| `scalev email logs [ID] [--app ID] [--status STATUS] [--recipient ADDRESS] [--since ISO] [--page-size N] [--cursor TOKEN]` | List transactional emails from the last 30 days |
| `scalev email cancel ID` | Cancel a scheduled email |
| `scalev email domains list [--page-size N] [--cursor TOKEN]` | List business sender identities shared with Mailev |
| `scalev email domains add DOMAIN [--name NAME]` | Add a business sender domain |
| `scalev email domains verify ID` | Recheck sender verification and Mailketing DKIM |
| `scalev email webhooks listen [--forward-to URL] [--after-id ID] [--since ISO] [--cursor TOKEN] [--app ID] [--recipient ADDRESS] [--page-size N] [--once]` | Listen for email events and optionally forward them to a local HTTP server. |

## Agent skills

| Command and options | What it does |
| --- | --- |
| `scalev skill list` | List official agent skills in the public catalog. |
| `scalev skill install [NAME \| --all] [--global]` | Install an official agent skill. |
| `scalev skill update [--global]` | Refresh installed skills and back up the legacy Pages skill. |
