---
title: "Shipping Providers"
excerpt: "Learn which services each shipping provider offers."
deprecated: false
hidden: false
metadata:
  robots: index
---

A shipping provider can help a merchant show prices at checkout, arrange shipments or follow parcels. Check which services the provider offers before you connect an account.

| Service | What it covers |
| --- | --- |
| Shipping rates | Quotes for the buyer’s address and cart at checkout |
| Shipment booking | Waybills, pickup requests and cancellations |
| Tracking | Shipment status updates |
| Fulfillment | Warehousing, inventory, picking and packing |

Lincah and Mengantar provide shipping rates, shipment booking and tracking. A shipping quote gives the buyer a price. The merchant still needs to book the shipment before a courier can collect the parcel.

## Build a shipping plugin

You host the account setup page and the endpoints for your service. For a v1 shipping plugin, implement rates, booking, cancellation, shipment lookup and tracking events. Scalev creates the shipping label from the booking details you return.

1. [Register a plugin and map courier services](/docs/shipping-providers-register-plugin).
2. [Sign requests and verify signatures](/docs/shipping-providers-sign-requests).
3. [Connect a merchant’s shipping account](/docs/shipping-providers-connect-merchant).
4. [Implement the plugin endpoints](/docs/shipping-providers-plugin-endpoints).
5. [Send booking results and tracking updates](/docs/shipping-providers-events).
6. [Test your plugin in the sandbox](/docs/shipping-providers-test-scenarios).

## Keep accounts and shipments separate

Use the signed connection ID to select the merchant’s account. Save each Scalev shipment ID with your permanent shipment reference and the tracking number. Keep the tracking number as text to preserve leading zeros. If a merchant books again after a confirmed cancellation, the new shipment has a different ID. Send updates about the original parcel to its original connection and shipment.

Register your plugin separately for sandbox and production. Use different keys, account records and endpoints in each environment. Point the sandbox at a simulator so a test cannot dispatch a courier or incur a charge.
