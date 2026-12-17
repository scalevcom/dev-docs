---
title: "Landing pages with the CLI"
excerpt: "Edit HTML locally, validate a checkout, save a draft and publish a specific version with the Scalev CLI."
deprecated: false
hidden: false
metadata:
  robots: index
---
Use `scalev pages` from any directory with Node.js 22 or newer. You can work without a Scalev Apps project. Page authoring supports HTML Mode only. Builder mode is deprecated.

See [Scalev CLI](/docs/scalev-cli) to switch businesses, check permissions and update the CLI. See the [Pages commands](/docs/scalev-cli-commands#pages-and-saved-displays) for syntax and the [CLI to API mapping](/docs/scalev-cli-reference#pages-and-saved-displays) for HTTP requests.

## Set up a page folder

```sh
npm install -g @scalev/cli@latest
mkdir my-page
cd my-page
scalev pages setup
```

Sign in through your browser if prompted. Choose a business if you approved several. Setup installs the `scalev-pages` skill for coding agents and keeps all edits local.

- For an existing page, choose its name and slug, then select a saved version. The CLI marks the latest and published versions and saves the HTML to `index.html`. Keep the page ID and latest display ID from the suggested commands.
- For a new page, enter a name and URL slug. Edit `index.html` and `page.json`. Run `scalev pages create --file page.json --html index.html` to save an unpublished draft. For a checkout, configure the store and items first.

If you already use Apps, run `scalev auth login` to authorize both Apps and Pages. Run `scalev help` to list command groups or `scalev help pages` for page commands.

## Use a known business or automate setup

```sh
scalev auth login --business BUSINESS_ID
scalev pages list --page-size 20 --json
```

Replace `BUSINESS_ID` with the business unique ID. Use `--profile NAME` to keep multiple logins and `--business BUSINESS_ID` to select a connected business for one command. Add `--with-page-tracking` to the login command if you also need to manage pixels, tag containers or Google Ads destinations.

For automation, supply a scoped `SCALEV_API_KEY` through the environment. The key takes precedence over a saved login. See [Landing Pages API](/docs/landing-pages-api) for scopes and request bodies. Keep credentials out of your HTML and source control.

Use `--json` to read results in scripts. Use `--file -` to read JSON from stdin or `--dir DIR` to resolve paths in another directory. To give your coding agent the workflow, run `scalev skill install scalev-pages` in your page directory.

## Verify a custom WhatsApp number

If publishing requires a verified custom phone, run `scalev pages phone check PAGE --display DISPLAY` for the version you want to publish. The [phone verification commands](/docs/scalev-cli-reference#page-phone-verification) support a private WhatsApp link or a code sent to the phone. Ask the owner before sending anything. Sending a code may use quota or incur a Volt charge. Verification leaves the page unpublished.

## Create a draft

Save a complete document as `index.html`, including your styles and scripts. Create a sales page with no checkout form.

```sh
scalev pages create --name "Launch" --slug launch --html index.html
scalev pages displays list PAGE_ID
```

Replace `PAGE_ID` with the numeric `id` from the create response. Scalev saves the first version as a draft by default. A page can have a draft even when its `current_page_display_id` and `page_display` are null. Read the saved display to confirm its render mode.

### Create a checkout

Choose the store and sellable items before the first save. Saving even a draft binds the checkout to that store.

```sh
scalev pages stores list
scalev pages stores products STORE_ID
scalev pages stores bundles STORE_ID
```

Use the numeric store ID and the selected `variants[].id` or `bundle_price_options[].id`. Replace the example values in `page.json` with those IDs. Follow the [HTML Mode runtime guide](/docs/html-mode-runtime) to implement the form in your document.

```json
{
  "name": "Launch checkout",
  "slug": "launch-checkout",
  "is_published": false,
  "page_display": {
    "render_mode": "html_mode",
    "meta": { "title": "Launch checkout" },
    "form_display": {
      "store_id": 123,
      "variant_ids": [456],
      "bundle_price_option_ids": [],
      "after_submit_event": "success_page"
    }
  }
}
```

```sh
scalev pages create --file page.json --html checkout.html
```

The CLI puts the HTML in `page_display.html_document`. You can also include the document in the JSON and omit `--html`. See [checkout success paths](/docs/html-mode-checkout-success-paths) for other destinations.

## Edit a saved version

Use the numeric page and display IDs for editing. Choose a saved version deliberately. The newest draft can differ from the published version. Unsaved changes in Studio stay in Studio.

```sh
scalev pages list --search launch
scalev pages get PAGE_ID
scalev pages displays list PAGE_ID
scalev pages displays get PAGE_ID DISPLAY_ID
scalev pages pull PAGE_ID --display DISPLAY_ID --out draft.html
```

`pull` writes the authored HTML to a new file. It refuses to overwrite existing files. If a legacy display only has split source fields, inspect them with `displays get` and follow the [HTML Mode compatibility guidance](/docs/landing-pages-api).

Edit `draft.html`, validate it, then save a new draft. Replace `LATEST_ID` with the latest display ID you reviewed.

```sh
scalev pages validate PAGE_ID --html draft.html --json
scalev pages push PAGE_ID --html draft.html --if-latest LATEST_ID --json
scalev pages displays get PAGE_ID NEW_DISPLAY_ID
```

- Validation returns warnings and field errors. A result of `valid: false` exits with a nonzero status. `push` validates the same body again and saves only if valid.
- `--if-latest` checks the newest saved display before validation. Someone can still edit the page between this check and the save. Check the returned ID and read the saved version before publishing. After a timeout, check history before repeating a write.
- An HTML-only push uses the latest saved checkout settings, routing, metadata, CSP and tracking. Pulling an older document does not restore its settings.
- To change settings, add `--file display.json` to both commands. Supply only writable display fields at the top level. Only page creation uses the nested `page_display` wrapper. Omit `tracking_config` to preserve existing selections. Follow the [tracking revision rules](/docs/landing-pages-api) when changing them.
- `pages displays validate` and `pages displays create` also run the validation and draft save workflows respectively.

## Publish a reviewed display

Review the draft in Studio. Replace `NEW_DISPLAY_ID` with the exact saved version you approved.

```sh
scalev pages publish PAGE_ID --display NEW_DISPLAY_ID --yes
scalev pages get PAGE_ID
scalev pages public PAGE_ID
```

Verify `is_published` and `current_page_display_id`. The authenticated `public` command returns rendering data. Check the buyer URL separately in a browser.

| Task | Command |
| --- | --- |
| List compact records | `scalev pages list --simplified` |
| Update page metadata, which can affect the live page immediately | `scalev pages update PAGE_ID --file patch.json` |
| List available tags | `scalev pages tags list` |
| Replace tags using a body such as `{"tags":["launch"]}` | `scalev pages tags set PAGE_ID --file tags.json` |
| Unpublish | `scalev pages unpublish PAGE_ID --yes` |
| Delete a saved display | `scalev pages displays delete PAGE_ID DISPLAY_ID --yes` |
| Delete a page | `scalev pages delete PAGE_ID --yes` |

Page creation or update requests that publish content require `--yes`. Use `--next-cursor VALUE` or `--previous-cursor VALUE` to follow paginated results.

## Look up store and tracking records

Run these commands after `scalev pages`. Replace `STORE` and `ID` with the corresponding Scalev record IDs.

| Task | Command |
| --- | --- |
| Inspect products and bundles | `stores variant STORE ID`, `stores bundle STORE ID`, `stores bundle-price-option STORE ID` |
| Find checkout choices | `stores sales-people STORE`, `stores payment-methods STORE`, `stores payment-accounts STORE`, `stores pages STORE` |
| Search catalog knowledge | `stores product-knowledge STORE --search TEXT` with optional `--product-id`, `--variant-id` and `--limit` |
| Find supported events | `tracking fb-standard-events`, `tracking tiktok-standard-events`, `tracking kwai-standard-events --type client` |
| Manage tracking records | `tracking fb-pixels list`, `tracking fb-pixels get ID`, `tracking fb-pixels create --file record.json`, `tracking fb-pixels update ID --file record.json`, `tracking fb-pixels delete ID --yes` |

You can substitute `tiktok-pixels`, `kwai-pixels` or `gtm` for `fb-pixels`. Use `--type client` or `--type server` for Kwai lists. For Google Ads, use `tracking google-ads` with `list`, `get`, `create` or `update` and a destination UUID where applicable. Use `validate UUID` to check the configuration or `disable UUID --yes` to stop delivery. These records can affect multiple pages.

## Call the page runtime

Supply the published page's `SCALEV_PAGE_API_KEY` through the environment. Pass its public `unique_id` and actual origin, including the scheme. Runtime commands never send business credentials.

```sh
scalev pages runtime locations PAGE_UID --origin https://shop.example.com --search Bandung
scalev pages runtime summary PAGE_UID --origin https://shop.example.com --file summary.json
```

Use the matching v3 request body for each operation. The same page, origin and buyer verification requirements apply as in the [page runtime](/docs/html-mode-runtime).

- Location lookups include `locations`, `provinces`, `cities` with `--province-id`, `subdistricts` with `--city-id`, and `postal-codes PAGE_UID LOCATION_ID`.
- Checkout calculations include `discount`, `shipping-options` and `summary`.
- `orders`, `meta-events`, `tiktok-events`, `snackvideo-events`, `start-intent` and `update-intent` require `--file FILE --yes`. **These commands perform real writes.** Use Studio preview for simulated checkout.
- `start-intent --json` returns a private write token. Keep the output out of logs. Pass the token through `SCALEV_CHECKOUT_INTENT_TOKEN` only for `update-intent PAGE_UID INTENT_UUID`.
