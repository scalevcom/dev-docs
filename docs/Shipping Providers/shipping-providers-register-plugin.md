---
title: "Register your plugin"
excerpt: "Submit a shipping plugin manifest, map your courier services, and get your plugin reviewed."
deprecated: false
hidden: false
metadata:
  robots: index
---

A plugin belongs to an OAuth app. Registering the app identifies your service. Each business authorizes its own shipping connection on Scalev.

## Before you start

- Create an app in **Settings → Developers → OAuth Apps**. You need permission to update apps.
- Serve your plugin over HTTPS on a public address.
- Create an Ed25519 key pair for each environment. Store the private key in a secret manager. Encode the 32-byte public key as Base64 for the manifest.

## Submit a manifest

Open the app and choose **Shipping plugin**. Pick the environment, choose a provider code, and enter your manifest. Replace the sample URLs, catalog version, service codes and public key with your own values.

```json
{
  "protocol": "v1",
  "name": "Contoh Shipping",
  "description": "Pickup from 200 cities, every day.",
  "logo_url": "https://shipping.example/logo.png",
  "support_email": "support@shipping.example",
  "support_url": "https://shipping.example/help",
  "setup_url": "https://shipping.example/scalev/setup",
  "service_origin": "https://shipping.example",
  "capabilities": ["discounted_rates", "stored_origins"],
  "requested_data": [
    "recipient_contact",
    "recipient_address",
    "parcel",
    "origin_contact",
    "origin_address"
  ],
  "catalog_version": "catalog_9f1c02ab77de",
  "services": [
    { "courier": "jne", "service": "REG" },
    { "courier": "jne", "service": "YES" }
  ],
  "keys": [
    { "id": "key-2027-01", "public_key": "JrQLj5P/89iXES9+vFgrIy29clF9CC/oPPsw3c5D0bs=" }
  ]
}
```

| Field | Rules |
| --- | --- |
| `protocol` | `v1`. |
| `name`, `description`, `logo_url` | What merchants see. At most 100 characters for the name and 500 for the description. |
| `support_email`, `support_url` | At least one of them. |
| `setup_url` | The page that registers or signs in a merchant. HTTPS. |
| `service_origin` | Where Scalev calls you, such as `https://shipping.example`. HTTPS, without a path. |
| `capabilities` | The optional features you support. |
| `requested_data` | What a booking sends you. Merchants see this list before they agree. The five values in the example are required. With `cod`, also list `goods_value` and `cod_amount`. |
| `catalog_version` | The catalog your mapping is based on. |
| `services` | Every courier service you support, in Scalev's codes. |
| `keys` | One to three Ed25519 public keys, each with its own ID. |

Choose a permanent provider code using lowercase letters, digits and underscores.

After the submission, the page shows your **provider ID** and **Scalev's public key** for that environment. Your plugin needs both.

## Map your courier services

Select the courier and service codes on the **Shipping plugin** page. After registration, you can also [read the catalog](/reference/listshippingprovidercatalog) with a signed `GET /v3/shipping-providers/catalog`. Follow the pagination cursor to the last page. If you receive a `429`, wait for `Retry-After` and retry only that GET with the same cursor and a fresh signature.

- Use Scalev's codes in your manifest, rates, and bookings, and translate them to your own codes inside the plugin.
- If a service is missing, name it under **Missing services** in your submission. Only Scalev can add one.
- A retired service stays in the catalog with `is_active: false`. Scalev stops asking you for its rates. Existing shipments keep working.

## Choose optional features

Declare `cod` for cash on delivery, `discounted_rates` for merchant discounts and `balance` for balance checks. Use `stored_origins` if you keep pickup addresses. Include `dangerous_goods` only if you can handle those parcels.

## Test your plugin

1. Submit a sandbox manifest.
2. Choose **Connect** and go through your own setup page. See [Connect a merchant](/docs/shipping-providers-connect-merchant).
3. Choose **Run test**. Scalev calls your plugin the way a real order would, with synthetic people and addresses, and shows a report.
4. Send a signed `tracking.updated` event for the shipment the report names.

[Test your plugin](/docs/shipping-providers-test-scenarios) explains each check.

## Get reviewed

Pass the sandbox [shipment closure check](/docs/shipping-providers-test-scenarios) for the same app and provider code. Submit your production manifest with the production URLs and public keys. Scalev reviews the following items.

- Who you are, and that you control the addresses in your manifest.
- The name, description, and logo merchants will see.
- That you ask only for data you need.
- Your setup page, for new and existing accounts.
- Your sandbox report and service mapping.
- Your support contact, and how you handle lost responses and repeated events.

If Scalev rejects a version, the reason is on the **Shipping plugin** page. Every later change to the manifest is a new version and is reviewed again. Until it is approved, your current version stays live.

## Rotate a key

1. Add the new key next to the old one and submit the manifest.
2. After approval, sign with the new key.
3. Submit again without the old key.

Scalev's own key for you has an ID as well. Look the key up by the `keyid` of each request, so a second key can be added without downtime.
