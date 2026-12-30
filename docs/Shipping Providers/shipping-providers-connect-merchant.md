---
title: "Connect a merchant"
excerpt: "Register or sign in a merchant on your setup page and confirm the connection to Scalev."
deprecated: false
hidden: false
metadata:
  robots: index
---

The merchant selects **Register** or **Connect** under **Settings → Shipping Providers**. Scalev shows your OAuth app, the business and the requested shipping permissions. After approval, Scalev opens your setup page. Your signed confirmation activates the business installation.

Scalev manages this OAuth installation. You sign each request and skip the authorization code and token exchange. Your shipping permissions cover account setup, quotes, shipment operations and status events. If you declare `stored_origins`, merchants also approve storing pickup addresses.

Merchants can manage the same connection under **Settings → OAuth Apps** and **Settings → Shipping Providers**. Access belongs to the business and continues if the person who authorized the app leaves. A pause stops new shipments. Keep sending updates for existing shipments until the merchant disconnects.

## 1. Receive the merchant

Read the query parameters when Scalev opens your `setup_url`.

| Parameter | Meaning |
| --- | --- |
| `setup_id` | This connection attempt. |
| `setup_proof` | A one-time secret that belongs to it. |
| `intent` | `register` for a new account with you, `connect` for an existing one, or [`update_credentials`](#when-the-merchant-has-a-new-key) for a connected one. |
| `connection_id` | The existing connection ID for `update_credentials`. |
| `return_url` | Where the merchant goes afterwards. |

Keep `setup_proof` out of your logs and analytics, and out of the addresses of your other pages. Move these values into your own server session and redirect to an address without them. A single setup page can instead carry them as hidden form fields, if it sends `Cache-Control: no-store` and `Referrer-Policy: no-referrer` and loads nothing from other sites.

Register or sign in the merchant with your usual flow. Never ask for a Scalev password. Show which account will be connected, and let the merchant agree.

## 2. Confirm the connection

Send a signed request from your server. Replace the example ID and proof with the values from the setup session.

```http
POST /v3/shipping-providers/setups/0199f0c2-4c11-7a20-b1d5-6e7f8091a2b3/confirm
Host: api.scalev.com
Content-Type: application/json

{
  "setup_proof": "<setup_proof>",
  "account_ref": "merchant-2041",
  "account_label": "Toko Contoh"
}
```

```json
{
  "connection_id": "0199f0c2-5d7e-7c3a-8a51-0f6a7c1b2d3e",
  "status": "active"
}
```

- `account_ref` is your permanent reference for the account, up to 255 characters. Never send a key or a password.
- `account_label` is the name the merchant recognizes, up to 100 characters.
- `capabilities` is optional. Send it when this account can use only some of your approved capabilities.

Store the connection ID with the merchant's account. Every later request from Scalev names it.

If the response is lost, repeat the identical confirmation with a fresh signature and nonce. Scalev returns the same connection. See [Confirm a merchant connection](/reference/confirmshippingprovidersetup) for the request and response fields.

## 3. Return the merchant

After the confirmation succeeds, redirect the merchant to `return_url` exactly as you received it. Validate the HTTPS origin and path against your allowed Scalev return addresses for this environment before redirecting. Scalev checks the connection itself and does not read any result from the address.

If the merchant cancels, send them to `return_url` without confirming. They can start again.

## When the confirmation is refused

| Status | `error_code` | What to do |
| --- | --- | --- |
| `403` | `invalid_proof` | The proof does not belong to this setup. Ask the merchant to start again in Scalev. |
| `404` | | The setup does not exist for your provider. Check that you use the right environment. |
| `409` | `setup_expired` | A setup lasts 30 minutes. The merchant starts again. |
| `409` | `setup_closed` | It was already completed, canceled, or refused. |
| `409` | `setup_outdated` | Your approved manifest changed in the meantime. The merchant starts again and agrees to the new version. |
| `409` | `consent_required`, `already_connected` | Ask the merchant to check the existing connection and approval in Scalev before trying again. |
| `409` | `account_conflict` | The business is connected to another account with you. The merchant disconnects that one first, or uses a key of the connected account. |
| `409` | `not_connected` | The merchant disconnected during `update_credentials`. |
| `409` | `provider_paused` | Scalev paused new connections with your plugin. Contact Scalev. |
| `409` | `member_not_allowed`, `plan_not_eligible` | The member's permission or the business's plan changed. The merchant resolves it in Scalev. |
| `422` | `invalid_confirmation` | `account_ref` or `account_label` is missing or too long, or a capability is unknown. |

## When the merchant has a new key

A merchant whose API key or login changed chooses **Update access** in Scalev. Your setup page then opens with `intent=update_credentials` and the `connection_id` that stays.

1. Take the new key, and check that it opens the account of that connection. If it opens another one, say so and confirm nothing.
2. Confirm the setup with the same `account_ref` as before. Scalev refuses another one with `account_conflict`.
3. Verify that the returned connection ID matches the account before saving its new key. Use it for everything from then on, shipments on their way included.

The connection keeps its ID, couriers, pickup points, and shipments. This also works while the connection or your plugin is paused.

## Afterwards

Merchants can pause or disconnect their shipping account in Scalev.

- **Pause** stops new rates and bookings. Tracking, cancellations, and your events for existing shipments continue. Scalev can pause your plugin for every merchant in the same way.
- **Disconnect** ends the connection. Scalev stops calling you for it and refuses your events with `403` and `connection_inactive`. Do not repeat them.

A merchant who connects again gets a new connection ID.
