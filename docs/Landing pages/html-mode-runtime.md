---
title: "Landing page runtime"
excerpt: "Use window.Scalev for page data, checkout, location lookup, analytics, and visitor prefill."
deprecated: false
hidden: false
metadata:
  robots: index
---
The landing page runtime exposes `window.Scalev` to your page JavaScript. Use it to read public page and store data, look up locations, handle checkout, send analytics events, and manage visitor prefill.

Use the documented methods instead of calling private Scalev URLs directly. Scalev manages authentication and validates checkout requests for the current page.

## Availability

The runtime is available on published HTML Mode pages and Builder pages served in **Fast mode**. Check for the methods you need before enabling controls that depend on them; a standard Builder page may not expose this API.

On HTML Mode pages, Scalev inserts the runtime before the trailing top-level script block. Scripts that run earlier should initialize after `DOMContentLoaded`. This pattern also handles scripts loaded after that event:

```js
function initializePage() {
  const scalev = window.Scalev;
  if (!scalev?.data?.get) {
    // Leave controls that require the runtime disabled.
    return;
  }

  const data = scalev.data.get();
  // Render your controls from data, then attach handlers before enabling them.
}

if (document.readyState === "loading") {
  document.addEventListener("DOMContentLoaded", initializePage, { once: true });
} else {
  initializePage();
}
```

On HTML Mode pages, external scripts and resources need the appropriate page CSP permission. Preserve script order when one script depends on another.

HTML Mode editor previews simulate commerce, location, and prefill behavior. They do not create real orders or send platform analytics. Simulated orders include `redirectUrl: "#scalev-preview-order"`. Verify your integration on a published page before treating it as a working checkout.

Most methods are asynchronous and return a `Promise`. `Scalev.data.get()`, `Scalev.diagnostics.get()`, and `Scalev.checkout.updateIntent()` are synchronous.

Runtime method payloads and responses use camelCase object keys. The runtime handles the backend casing internally, so page JavaScript should not send snake_case keys. Runtime methods also return the JavaScript-visible result directly. They remove backend collection containers such as `data` and `is_paginated` before returning arrays.

String enum values and provider-owned blobs keep their original values. For example, `success_page`, `direct_to_whatsapp`, analytics `parameters`, `metadata`, and `customData` are not renamed.

## Store context

`Scalev.data.get().store` contains the store summary, products, and bundle price options available to the current page. Treat it as the page-specific checkout catalog. For an HTML Mode page, select **Store Context** and the products or bundles you want to make available.

`Scalev.data.get().afterCheckout`, when present, describes the page's after-checkout configuration. After checkout, use the resolved `order.redirectUrl` from `Scalev.checkout.createOrder()` instead of rebuilding a URL from this configuration.

If the page has no store context, treat `store` as unavailable. Rely on methods such as `Scalev.data.get()`, `Scalev.analytics.track()`, and `Scalev.prefill.get()` without adding checkout controls.

## Security rules

- Keep API keys, business-user JWTs, storefront API keys, customer tokens, cookies, and credentials out of page JavaScript.
- Use documented `window.Scalev` methods instead of private Scalev URLs or private APIs.
- Create orders only after a visitor intentionally submits a form.
- Prefer `Scalev.checkout.createOrder()` on submit; it validates the payload before the order is persisted.
- Use only selected products, bundles, prices, inventory, payment methods, shipping options, and customer identity values present in the runtime data.

## `Scalev.data.get()`

Returns the current page's public data synchronously. Visitor prefill and internal analytics configuration are excluded. Read visitor-specific form values through `Scalev.prefill.get()`.

```js
const data = Scalev.data.get();
```

Response example:

```json
{
  "page": {
    "id": 1,
    "uniqueId": "pageUid",
    "username": "brand"
  },
  "store": {
    "id": 1,
    "uniqueId": "storeUid",
    "name": "Main Store",
    "paymentMethodOptions": [
      {
        "value": "bt:BCA:paymentAccountUid",
        "display": "Bank Central Asia",
        "logoUrl": "https://cdn.scalev.com/icons/BT_BCA.png"
      },
      {
        "value": "cod",
        "display": "COD",
        "logoUrl": "https://cdn.scalev.com/icons/cod.png"
      }
    ],
    "products": [
      {
        "id": 1,
        "name": "Product",
        "variants": [
          {
            "id": 10,
            "uniqueId": "variantUid",
            "name": "Default",
            "price": 99000,
            "availableQty": 12
          }
        ]
      }
    ],
    "bundlePriceOptions": [
      {
        "id": 20,
        "uniqueId": "bundleOptionUid",
        "name": "Bundle",
        "price": 179000
      }
    ]
  },
  "afterCheckout": {
    "type": "other_page",
    "otherPagePath": "/thank-you"
  }
}
```

Use `store.paymentMethodOptions` to render payment choices. Render `display`, show `logoUrl`, and submit the selected `value` as `paymentMethod`. Scalev omits e-payment methods that cannot be executed with a verified fee schedule when the store passes provider transaction fees to the customer; do not recreate hidden options from saved store configuration.

Payment option values are already flattened:

- `va:BRI` means virtual account for BRI.
- `bt:BCA:paymentAccountUid` means manual bank transfer for the represented BCA account.
- Regular values such as `cod`, `qris`, `invoice`, `alfamart`, or `gopay` keep their original values.

## Location methods

Use these methods for address and shipping forms.

```js
const provinces = await Scalev.location.provinces();
const cities = await Scalev.location.cities(provinces[0].id);
const subdistricts = await Scalev.location.subdistricts(cities[0].id);
const postalCodes = await Scalev.location.postalCodes(subdistricts[0].id);
```

Use `Scalev.location.search({ search: "Cakung", pageSize: 20 })` to search kelurahan/desa across cities. It returns normalized location rows. Use **Kecamatan/Kelurahan** as the picker label. `subdistricts(cityId)` is a cascading lookup and requires a selected city; it is not a global search.

For a search picker that loads more results, pass `{ pagination: true }` as the second argument. The response then contains `data`, `hasNext`, and `nextCursor`. Pass the returned cursor with the same search query to load the next batch. Numeric `page` parameters are not supported.

```js
const first = await Scalev.location.search(
  { search: "Bandung", pageSize: 25 },
  { pagination: true }
);
if (first.hasNext && first.nextCursor) {
  const next = await Scalev.location.search(
    { search: "Bandung", pageSize: 25, nextCursor: first.nextCursor },
    { pagination: true }
  );
}
```

Omit the second argument to keep the default array response.

`search`, `provinces`, `cities`, and `subdistricts` accept optional query objects:

```js
const provinces = await Scalev.location.provinces({ search: "Jawa" });
```

Province and city responses use `{ id, name }`. Location search and subdistrict responses use `id`, `name`, `kelurahanName`, `cityName`, `provinceName`, and `display`. The `name` combines the kecamatan and kelurahan, such as `Coblong, Sekeloa`; `kelurahanName` is `null` on legacy kecamatan rows. Render full labels with `[row.provinceName, row.cityName, row.name].filter(Boolean).join(", ")`. Do not split `display` to infer administrative fields.

Despite its historical name, `destination.subdistrictId` takes the selected location row ID, including a kelurahan/desa row. Pass that same ID to `postalCodes` and checkout helpers. Saved legacy kecamatan IDs remain valid; never replace a selected row with its parent ID.

Response examples:

```json
[
  {
    "id": 31,
    "name": "DKI Jakarta"
  }
]
```

```json
[
  {
    "id": 3171,
    "name": "Kota Jakarta Pusat"
  }
]
```

```json
[
  {
    "id": 9090,
    "name": "Gambir",
    "kelurahanName": null,
    "cityName": "Kota Jakarta Pusat",
    "provinceName": "DKI Jakarta",
    "display": "Gambir, Kota Jakarta Pusat, DKI Jakarta"
  }
]
```

```json
[
  {
    "postalCode": "10110"
  }
]
```

## `Scalev.checkout.updateIntent(payload)`

Schedules a debounced checkout-intent snapshot and returns synchronously. Use the same `customer`, `destination`, `items`, `paymentMethod` and `discountCode` fields as your checkout payload when your controls are not represented by the standard form fields the runtime observes.

This method does not complete an intent. Completion belongs to a successful `Scalev.checkout.createOrder()` response. Do not mark checkout complete on a click, failed request or redirect attempt.

## `Scalev.checkout.validateDiscount(payload)`

Validates a discount code for a checkout payload.

```js
const result = await Scalev.checkout.validateDiscount({
  discountCode: "PROMO10",
  grossRevenue: 179000,
  netProductPrice: 179000,
  shippingCost: 0,
  paymentMethod: store.paymentMethodOptions?.[0]?.value || "cod"
});
```

Response example:

```json
{
  "discountCode": {
    "code": "PROMO10",
    "appliedTo": "product_price",
    "amountType": "fixed",
    "amount": 10000,
    "isEnabled": true
  },
  "eligibilityDetails": {
    "isEnabled": true,
    "isExpiryCheck": true,
    "isUsageLimitCheck": true,
    "isMinimumRevenueCheck": true,
    "isLimitedToPagesCheck": true,
    "isLimitedToPaymentMethodsCheck": true,
    "isPageDiscountActive": true,
    "isAmountNotZero": true
  },
  "isEligible": true,
  "discountCodeDiscount": 10000
}
```

## `Scalev.checkout.shippingOptions(payload)`

Returns shipping options for the selected items, destination, and payment method. Use this as the only shipping lookup method.

```js
const shippingOptions = await Scalev.checkout.shippingOptions({
  paymentMethod: selectedPaymentOption.value,
  destination: {
    subdistrictId: selectedSubdistrictId,
    postalCode: selectedPostalCode
  },
  items: [
    {
      type: "product",
      variantUniqueId: firstVariant.uniqueId,
      quantity: 1
    }
  ]
});
```

Pass the chosen option back as one `shipping` field in `estimateSummary` and `createOrder`. The runtime prepares the checkout request from that option. Options include `logoUrl` when a courier code is available.

Response example:

```json
[
  {
    "courierServiceId": 48,
    "courierCode": "anteraja",
    "serviceCode": "ND",
    "name": "Next Day",
    "cost": 15300,
    "etd": "1",
    "isCod": false,
    "warehouseUniqueId": "warehouseUid",
    "courierAggregatorCode": null,
    "logoUrl": "https://cdn.scalev.com/assets/images/kurir/anteraja.png"
  }
]
```

Recommended method payload:

```json
{
  "items": [
    { "type": "product", "variantUniqueId": "variantUid", "quantity": 1 },
    {
      "type": "bundle",
      "bundlePriceOptionUniqueId": "bundleOptionUid",
      "quantity": 1
    }
  ],
  "destination": { "subdistrictId": 12345, "postalCode": "10110" },
  "paymentMethod": "cod"
}
```

## `Scalev.checkout.estimateSummary(payload)`

Returns a checkout summary for pages that show a buyer-facing breakdown before submit.

This method is optional. Pass the same item, destination, payment, and `shipping` that you will send to `Scalev.checkout.createOrder(payload)`.

The result does not replace order creation validation. Scalev still validates and applies final shipping, discount, extra-fee, and total amounts during order creation before the order is persisted.

```js
const shipping = shippingOptions[0];

const payload = {
  destination: { subdistrictId: 12345, postalCode: "10110" },
  items: [
    { type: "product", variantUniqueId: firstVariant.uniqueId, quantity: 1 },
    {
      type: "bundle",
      bundlePriceOptionUniqueId: firstBundlePriceOption.uniqueId,
      quantity: 1
    }
  ],
  paymentMethod: selectedPaymentOption.value,
  shipping
};

const summary = await Scalev.checkout.estimateSummary(payload);
```

Recommended method payload:

```json
{
  "items": [
    { "type": "product", "variantUniqueId": "variantUid", "quantity": 1 },
    {
      "type": "bundle",
      "bundlePriceOptionUniqueId": "bundleOptionUid",
      "quantity": 1
    }
  ],
  "destination": { "subdistrictId": 12345, "postalCode": "10110" },
  "paymentMethod": "cod",
  "shipping": {
    "courierServiceId": 48,
    "courierCode": "anteraja",
    "serviceCode": "ND",
    "name": "Next Day",
    "cost": 15300,
    "etd": "1",
    "isCod": false,
    "warehouseUniqueId": "warehouseUid",
    "courierAggregatorCode": null,
    "logoUrl": "https://cdn.scalev.com/assets/images/kurir/anteraja.png"
  }
}
```

Response example:

```json
{
  "productPrice": 268000,
  "shippingCost": 15300,
  "otherIncome": 6500,
  "otherIncomeName": "Biaya Penanganan",
  "serviceFee": 2500,
  "grossRevenue": 292300
}
```

During delivery selection, you can explicitly pass `allowIncomplete: true`. If the address or shipping choice is incomplete, the response contains `{ isComplete: false, productPrice }` with current product pricing and no payable total. Display it as a product subtotal and keep checkout disabled until a later complete summary succeeds. Invalid items and unavailable shipping still return errors. Omitting this flag keeps the existing validation behavior. Never use an incomplete subtotal as `grossRevenue` or as permission to create an order.

Pass `includeBreakdown: true` to request backend-owned receipt details. The response additionally contains `lines` with `{ name, quantity, unitPrice, amount }`, `productDiscount`, and, for complete quotes, `discountCodeDiscount`. Amounts are decimal strings. Display these returned amounts directly; do not recalculate bundle discounts, eligibility or payment fees in page code. An incomplete quote can include lines but still has no payable total. Older servers may omit these optional fields; retain the aggregate subtotal in that case.

You can also pass `includeProvisional: true` with `allowIncomplete: true`. While delivery is missing, the response can include a separate `provisional` receipt with backend-calculated product prices, fees, discounts and `grossRevenue`, excluding shipping. Render those amounts directly. Keep `isComplete: false` authoritative: the provisional receipt never permits creating an order. You may allow the form button to show required-field validation, but do not call `createOrder` until a complete summary succeeds.

Older servers may omit `provisional`; continue showing only the product subtotal in that case.

Use `estimateSummary` when the checkout UI displays totals before submit. Refresh it whenever the selected items, quantities, destination, shipping option, discount, or payment method changes. Render `otherIncome` with `otherIncomeName` when it is non-zero, and render one `Biaya layanan` or `Service fee` row from `serviceFee` when it is non-zero.

`otherIncome` remains the store's existing Other Charges concept. `serviceFee` is one combined customer-facing fee for direct e-payment. Both can be non-zero in the same checkout. Scalev calculates Other Charges first, then uses the checkout amount plus `otherIncome` as the base for the Service Fee, and `grossRevenue` is the displayed and charged total.

Both fees are calculated by Scalev from the store's saved Service Fee and Other Charges settings. The page does not send a fee policy, a fee amount, or a fee quote, and there is no fee field to echo back into `createOrder`. Order creation recalculates both fees from the same store settings, so treat every summary value as a preview for the buyer. `serviceFee` is zero when the store charges no customer fee for the selected method, and it is always zero for `cod`, other non-e-payment methods, and `payment_link`, while saved Other Charges rules still apply.

A `payment_link` order is always created with `otherIncome` of zero, whatever the request contains. The Payment Link snapshots the store's Other Charges configuration and quotes both fees on the Scalev-hosted payment page once the buyer picks a concrete method.

## `Scalev.checkout.createOrder(payload)`

Creates a real public order and validates the payload. Call this only after a visitor intentionally submits the form.

```js
async function submitOrder(event) {
  event.preventDefault();
  const form = event.currentTarget;

  const data = Scalev.data.get();
  const store = data.store;
  const firstVariant = store.products[0].variants[0];
  const selectedPaymentOption = store.paymentMethodOptions[0];
  const selectedSubdistrictId = 12345;
  const selectedPostalCode = "10110";
  const items = [
    { type: "product", variantUniqueId: firstVariant.uniqueId, quantity: 1 }
  ];
  const destination = {
    subdistrictId: selectedSubdistrictId,
    postalCode: selectedPostalCode
  };
  const shippingOptions = await Scalev.checkout.shippingOptions({
    paymentMethod: selectedPaymentOption.value,
    destination,
    items
  });
  const shipping = shippingOptions[0];

  const payload = {
    customer: {
      name: form.elements.customerName.value,
      phone: form.elements.customerPhone.value,
      email: form.elements.customerEmail.value
    },
    destination: {
      address: form.elements.address.value,
      ...destination
    },
    items,
    paymentMethod: selectedPaymentOption.value,
    shipping
  };

  const order = await Scalev.checkout.createOrder(payload);
  return order;
}
```

Supported payload fields:

- Customer object: `customer.name`, `customer.phone`, `customer.email`
- Destination object: `destination.address`, `destination.subdistrictId`, `destination.postalCode`
- Payment field: `paymentMethod`
- Items list: `items[]` with `{ type: "product", variantUniqueId, quantity }` or `{ type: "bundle", bundlePriceOptionUniqueId, quantity }`
- Discount field: `discountCode`
- Optional post-payment override: `isPostPaymentRedirectEnabled` and `postPaymentRedirectUrl`

The post-payment fields are creation-only API inputs; Scalev does not add them as controls to your public form. Omit both fields to inherit the Checkout Page setting. Send `isPostPaymentRedirectEnabled: false` to force Scalev's hosted success flow for that order. Send `isPostPaymentRedirectEnabled: true` with an absolute HTTPS `postPaymentRedirectUrl` to replace the page setting for that order. Scalev snapshots the result, so an order update cannot change it later.

Do not submit top-level product or shipping discount fields. Product price and item-level adjustments belong on `items[]` when needed. Use `validateDiscount` to preview eligible discount code amounts, then pass the selected code as `discountCode` to `createOrder`.

For shipping selection, call `Scalev.checkout.shippingOptions(payload)`, let the visitor choose one option, then pass that whole option as `shipping` into summary and order calls.

Recommended method payload:

```json
{
  "customer": {
    "name": "Customer Name",
    "phone": "08123456789",
    "email": "customer@example.com"
  },
  "destination": {
    "address": "Customer address",
    "subdistrictId": 12345,
    "postalCode": "10110"
  },
  "items": [
    { "type": "product", "variantUniqueId": "variantUid", "quantity": 1 }
  ],
  "paymentMethod": "cod",
  "shipping": {
    "courierServiceId": 48,
    "courierCode": "anteraja",
    "serviceCode": "ND",
    "name": "Next Day",
    "cost": 15300,
    "etd": "1",
    "isCod": false,
    "warehouseUniqueId": "warehouseUid",
    "courierAggregatorCode": null,
    "logoUrl": "https://cdn.scalev.com/assets/images/kurir/anteraja.png"
  },
  "discountCode": "PROMO10",
  "eventSourceUrl": "https://brand.myscalev.com/page",
  "utmSource": "ads"
}
```

For payment selection, render `store.paymentMethodOptions[].display`, render payment images from `store.paymentMethodOptions[].logoUrl`, and submit only the selected option `value` as `paymentMethod`.

Response example:

```json
{
  "orderId": "260601HPQSPBX",
  "status": "pending",
  "paymentStatus": "unpaid",
  "secretSlug": "orderSecretSlug",
  "redirectUrl": "https://brand.myscalev.com/o/orderSecretSlug/success",
  "publicOrderUrl": "https://brand.myscalev.com/o/orderSecretSlug",
  "paymentUrl": null,
  "productPrice": "90000.00",
  "productDiscount": "0.00",
  "shippingCost": "15300.00",
  "shippingDiscount": "0.00",
  "discountCodeDiscount": "10000.00",
  "otherIncome": "0.00",
  "otherIncomeName": "Biaya Lainnya",
  "serviceFee": "0.00",
  "grossRevenue": "95300.00",
  "paymentMethod": "bank_transfer",
  "paymentAccount": {
    "uniqueId": "paymentAccountUid",
    "financialEntityName": "Bank Central Asia",
    "accountNumber": "1234567890"
  },
  "courierService": {
    "id": 48,
    "name": "Next Day",
    "courier": {
      "name": "AnterAja",
      "code": "anteraja"
    }
  },
  "variants": {},
  "bundlePriceOptions": {
    "Bundle": {
      "bundlePriceOptionUniqueId": "bundleOptionUid",
      "quantity": 1
    }
  },
  "handlerPhone": null,
  "chatMessage": null
}
```

### After order creation

`createOrder` returns the order directly and does not navigate. The Scalev API resolves the immediate destination as `redirect_url`; the runtime exposes it as `order.redirectUrl`. This covers the configured After Checkout destination and payment-specific behavior, including PayLink and WhatsApp. If the configured destination cannot be resolved, the server returns the Scalev-hosted payment-instructions page (`/o/{secret_slug}/success`) as `order.redirectUrl`.

```js
const order = await Scalev.checkout.createOrder(payload);
const target = typeof order.redirectUrl === "string"
  ? order.redirectUrl.trim()
  : "";

if (target) {
  if (window.self !== window.top) {
    // Use the embedding parent's exact origin when you control it.
    window.parent.postMessage(target, "*");
  } else {
    window.location.assign(target);
  }
} else {
  // Handle older or unexpected responses without a redirect. Offer the returned
  // order.publicOrderUrl as a link; do not submit the order again.
  showOrderCreated(order);
}
```

Open the returned URL unchanged. Do not derive the destination from `afterCheckout`, infer it from a payment-method list, re-encode a WhatsApp message, or append the current query string. `order.paymentUrl` (the API's order-level `payment_url`) is deprecated and returned for backward compatibility only. Always use `order.redirectUrl` for checkout navigation, including PayLink. If an older or unexpected response has a missing or empty `redirectUrl`, the order can still have been created successfully; keep the buyer on the page, show a confirmation, and offer `order.publicOrderUrl` when available. Do not fall back to `paymentUrl`. This deprecation does not apply to provider URL fields inside a raw gateway payload.

This immediate redirect is separate from the post-payment destination snapshot. The page's post-payment setting stays private; hosted Scalev pages use the order's snapshot only after its payment status becomes `paid` or `settled`. Neither redirect proves payment. Provision external access from a verified `payment.received` webhook.

See [HTML Mode checkout success types](/docs/html-mode-checkout-success-paths) for the destination types, embedding behavior, and a reusable navigation helper.

### Error handling

Runtime methods reject the `Promise` with a JavaScript `Error`. Use `error.message` for UI copy. Use `error.status`, `error.data`, and `Scalev.diagnostics.get()` only for debugging.

Order errors also expose `error.orderOutcome`:

| Value | Meaning | Next action |
| --- | --- | --- |
| `not_submitted` | Validation or security verification failed before sending the order. | Correct the problem and allow another explicit submission. |
| `rejected` | The order endpoint rejected the request. | Show the error and allow the visitor to correct it. |
| `unknown` | The response was lost or the service could not confirm the outcome. An order may already exist. | Keep repeat submission blocked until the outcome is checked. |

Provide a loading state for your custom form and disable submission while a request is in flight. Calling `createOrder` does not add loading UI to your custom markup. Do not automatically retry an order. A successful order remains successful if saving prefill or forwarding analytics later fails.

```js
try {
  const order = await Scalev.checkout.createOrder(payload);
  return order;
} catch (error) {
  showFormError(error.message || "Order creation failed.");
}
```

## Checkout Flow offer pages

A Checkout Flow can show up to two upsells and two downsells after checkout. Offers start only after the original order is paid or settled through an electronic payment method. Bank transfer, COD, marketplace, and no-payment orders skip offers, even when the checkout page also offers E-Payment. Offer pages show only accept and decline actions. Buyer details, payment method, and delivery details come from the original order and from successful orders earlier in the same journey.

The default routes are:

| Offer | Accepted and paid | Declined |
| --- | --- | --- |
| Upsell 1 | Upsell 2 | Downsell 1 |
| Upsell 2 | Thank You | Downsell 2 |
| Downsell 1 | Upsell 2 | Downsell 2 |
| Downsell 2 | Thank You | Thank You |

Each journey follows the routes published at the original checkout. A missing next offer leads to Thank You. Offers that are disabled, out of stock, or already shown to this customer are skipped. An accepted offer moves on only after its payment is confirmed; until then the buyer sees payment instructions. Thank You lists every successful order from the journey.

### `Scalev.funnel`

An HTML Mode offer page runs in a sandboxed frame. There, `window.Scalev` exposes only `Scalev.funnel`. `Scalev.checkout`, `Scalev.analytics`, `Scalev.prefill`, and the other methods on this page aren't available, and `Scalev.data.get()` returns an empty object. Scalev also shows its own offer component below your HTML, with accept and decline buttons, the countdown, and the details step.

| Method | Result |
| --- | --- |
| `await Scalev.funnel.get()` | `id`, `status`, `offer` (`id`, `name`, `kind`, `slot`, `timerSeconds`), `expiresAt`, `products`, `customer`, and `destination`. |
| `await Scalev.funnel.summary()` | The current quote: product price, shipping, fees, and total, or `requiredFields` when details are missing. |
| `await Scalev.funnel.accept()` | Accepts the offer and resolves to `{ status }`. When payment is needed, the page navigates to the payment page. |
| `await Scalev.funnel.skip()` | Declines the offer and resolves to `{ status }`. |

These methods take no arguments. Scalev resolves prices, eligibility, stock, payment method, and shipping. Digital-only offers skip shipping. Physical offers ship to the original address with a current eligible shipping option. You don't build a checkout form or pass buyer details.

When required details are missing, `summary()` returns `requiredFields` and `offerProducts` without totals. Otherwise it returns an empty `requiredFields` array, `offerProducts`, `productPrice`, `shippingCost`, `otherIncome`, `otherIncomeName`, `serviceFee`, and `grossRevenue`. Amounts are IDR numeric strings. Each item in `offerProducts.items`, and in `products.items` from `get()`, has `price`, the resolved line total. Variants also have `originalPrice`, the current catalogue line total. A variant with an offer price costs the lower of that price and the current catalogue price. Treat the summary as a quote: accepting checks price and stock again, and prices from your HTML or the buyer can't change it. An invoice that already exists keeps its amount.

Wait for `summary()` before you enable accept; the offer can't be accepted until its quote has loaded. If required contact or delivery details are missing, `accept()` opens a details step in the offer component. It asks only for the missing fields and shows the recalculated total before creating the order. The promise stays pending during this step. If the buyer goes back, no order is created and the promise resolves to the current status. If the offer changed in the meantime, for example because it expired, the page loads the current state and the promise resolves to its status.

Failed calls reject with an `Error`; use `error.message` for UI copy. A call times out after 60 seconds, except while the buyer fills in the details step.

```html
<p id="offer-total"></p>
<button type="button" id="accept-offer">Add this offer</button>
<button type="button" id="skip-offer">Skip this offer</button>
<p id="offer-error" role="alert"></p>
<script>
document.addEventListener("DOMContentLoaded", async () => {
  const accept = document.getElementById("accept-offer");
  const skip = document.getElementById("skip-offer");
  const error = document.getElementById("offer-error");
  accept.disabled = true;
  try {
    const summary = await Scalev.funnel.summary();
    document.getElementById("offer-total").textContent = summary.requiredFields?.length
      ? "Complete delivery details after accepting to see the final total."
      : new Intl.NumberFormat("id-ID", { style: "currency", currency: "IDR" })
        .format(Number(summary.grossRevenue));
    accept.disabled = false;
  } catch (failure) {
    error.textContent = failure.message;
  }
  for (const [button, action] of [[accept, "accept"], [skip, "skip"]]) {
    button.addEventListener("click", async () => {
      accept.disabled = skip.disabled = true;
      try {
        await Scalev.funnel[action]();
      } catch (failure) {
        error.textContent = failure.message;
      } finally {
        accept.disabled = skip.disabled = false;
      }
    });
  }
});
</script>
```

The containing page keeps the private journey credential; your HTML never receives it. Each offer's countdown starts when the offer becomes available, which can be before the buyer opens it. Opening or reloading the page doesn't restart it. Scalev stores the deadline, so it's the same on every device and in email invitations. When an offer runs out, the journey ends at the normal Thank You page. An invoice created before the deadline stays payable until its own payment deadline.

Thank You lists the successful orders from this purchase, including offer orders paid later. Each order's access links appear for one hour after that order is confirmed. Product access is delivered per order and doesn't wait for the journey to finish.

### Custom HTML for the offer component

On a Builder offer page, you can replace only the **Penawaran** component with your own HTML: set **Tampilan komponen** to **HTML kustom**. Write the copy directly in your HTML; the text settings apply only to the built-in layout. The component supports HTML and inline CSS. Scripts and `<style>` blocks are removed.

The page fills these placeholders:

| Placeholder | Value |
| --- | --- |
| `{{offer.name}}`, `{{offer.kind}}` | Offer page name, and `upsell` or `downsell`. |
| `{{offer.product_names}}` | Names of all offer items. |
| `{{offer.subtotal}}`, `{{offer.quantity}}` | Product subtotal and total quantity. |
| `{{offer.original_subtotal}}`, `{{offer.discount}}`, `{{offer.discount_percent}}` | Current catalogue subtotal, total offer discount, and discount percentage. |
| `{{offer.countdown}}` | Time left on the offer. |
| `{{journey.purchased_names}}`, `{{journey.latest_purchase}}` | Products from all paid orders in this journey, and from the latest one. |
| `{{journey.offer_label}}`, `{{journey.offer_step_title}}`, `{{journey.offer_title}}`, `{{journey.offer_description}}` | Default label, step title, title, and description for this offer stage. |
| `{{item.name}}`, `{{item.quantity}}` | Item name and quantity. |
| `{{item.description}}`, `{{item.rich_description}}` | Item description, and its rich description with safe formatting only. The rich description falls back to the plain one. |
| `{{item.unit_price}}`, `{{item.line_total}}` | Unit price and line total. |
| `{{item.original_unit_price}}`, `{{item.original_line_total}}`, `{{item.discount}}` | Current catalogue unit price, catalogue line total, and discount for the item quantity. |
| `{{quote.total}}`, `{{quote.shipping}}`, `{{quote.fees}}` | Quoted total, shipping, and other fees. |

Amounts are formatted in IDR, such as `Rp 150.000`. Repeat item markup inside `{{#items}}...{{/items}}`; these blocks can't be nested. Outside a block, `item` is the first item. Values are escaped before insertion, except `{{item.rich_description}}`.

```html
<section>
  <h2>Complete your purchase</h2>
  {{#items}}
  <p>{{item.name}} × {{item.quantity}}: {{item.line_total}}</p>
  {{/items}}
  <strong>{{quote.total}}</strong>
  <button type="button" data-offer-action="accept">Add this offer</button>
  <button type="button" data-offer-action="skip">Skip this offer</button>
</section>
```

Include one `<button>` with `data-offer-action="accept"` and one with `data-offer-action="skip"`. If your HTML is missing either button, contains form controls, uses an unknown placeholder, or has an unclosed or nested `{{#items}}` block, the page shows the default offer HTML instead. The retired `{{checkout_fields}}` placeholder is removed.

## `Scalev.analytics.track(provider, payload)`

Forwards configured advertising-provider events through Scalev. These events are separate from [Web Analytics reports](/docs/web-analytics); this method does not create a first-party page view. Use the Web Analytics reporting API from your backend to read hosted-page traffic.

```js
await Scalev.analytics.track("facebook", {
  firstName: "Customer",
  phone: "08123456789",
  variants: [{ uniqueId: "variantUid", quantity: 1, price: 179000 }],
  events: [
    {
      eventName: "Lead",
      parameters: { value: 179000, currency: "IDR" }
    }
  ]
});
```

For Meta events, call the helper once. It sends the configured browser pixel event and the server event with the same event ID and handles `fbq` for you. Pass `eventId` on an event to reuse your own ID, or omit it and the runtime generates a new ID for each event. Unrelated pixels initialized by your own code are not targeted. Visitor permissions are checked separately for the browser and server events. The browser event starts before the server request, so a missing or failing browser SDK does not prevent an allowed server event, and a server failure does not stop the browser event. For `tiktok` and `kwai`, the method sends only the server event.

Server requests use keepalive when the final encoded body fits its 64 KiB limit; larger events use ordinary delivery and are not guaranteed to finish during navigation. When a button navigates away, start tracking without waiting for the result, and keep the payload small:

```js
checkoutButton.addEventListener("click", () => {
  void Scalev.analytics.track("facebook", {
    events: [{ eventName: "AddToCart", parameters: { content_type: "product" } }]
  });
  window.location.assign(checkoutUrl);
});
```

Where the visitor's country requires marketing consent, browser pixels and server events run only for partners the visitor allowed, either through the marketing category or individually. Elsewhere they run even if the visitor refused earlier. The runtime attaches the visitor's current choice to each request, so don't build or override it yourself. An order keeps the choice saved when it was created; later changes don't affect events for existing orders. See [Customer privacy settings](/docs/customer-privacy-settings).

Supported provider names:

- `facebook` (aliases: `fb`, `meta`)
- `tiktok`
- `kwai` (alias: `snackvideo`)
- `google_ads` (alias: `google`)

For native Google Ads, connect Google under **Settings → Integrations**. Configure the event-to-action
mapping in **Settings → Tracking → Google Ads**, then assign the destination
to this page or storefront. GTM is not required. The Google runtime sends browser
and server conversions with the same interaction ID:

```js
const interactionId = crypto.randomUUID();
await Scalev.analytics.track("google_ads", {
  eventName: "Contact",
  interactionId,
  parameters: { value: 0, currency: "IDR" }
});
```

Keep `interactionId` when retrying the same interaction. Generate a new ID for a
new interaction. If you also configure a widget event for the same interaction,
pass that ID to `Scalev.analytics.trackWidgetEvents({ googleAdsEvents: ["Contact"],
googleAdsEventsParameters: {}, interactionId })`. Google deduplicates only within
the same conversion action. Use the page and widget event editors for normal
configuration. The runtime sends the configured events automatically.

The native cart and checkout methods already send their automatic events.
`Purchase` is not accepted by this generic method or by page/button mappings;
it follows the order's payment and eligibility rules. A resolved call does not
prove Google ingestion, attribution or bidding use. Inspect delivery diagnostics
in Scalev. Advertising permission applies to both channels. Product remarketing
requires explicit feed-ID configuration and applicable consent; missing feed
mappings do not disable conversion tracking.

Response example:

```json
null
```

For `facebook`, `tiktok`, and `kwai`, this result means Scalev accepted the server event. It is not a delivery receipt from the advertising provider.

If no provider is passed, the runtime skips the call without contacting Scalev:

```json
{
  "skipped": true,
  "reason": "missing_analytics_provider"
}
```

For Meta, TikTok, and SnackVideo, if the visitor's choice blocks server events, the runtime skips the server request and returns the following. A permitted Meta browser event may still have been sent:

```json
{
  "skipped": true,
  "reason": "privacy"
}
```

If the analytics request fails, the checkout flow should continue and the runtime returns the following. The Meta browser event may already have been sent:

```json
{
  "skipped": true,
  "reason": "analytics_request_failed"
}
```

## `Scalev.prefill.get()`

Reads safe browser-scoped form prefill data.

```js
const prefill = await Scalev.prefill.get();
const customerName = prefill.customer?.name || "";
const customerPhone = prefill.customer?.phone || "";
const destinationAddress = prefill.destination?.address || "";
```

Response example:

```json
{
  "customer": {
    "name": "Customer Name",
    "phone": "08123456789",
    "email": "customer@example.com"
  },
  "destination": {
    "address": "Jl. Contoh No. 1",
    "subdistrictId": 9104,
    "postalCode": "12250"
  }
}
```

## `Scalev.prefill.save(form, metadata)`

Persists safe browser-scoped form prefill data in an encrypted cookie. Use this method rather than reading or writing the cookie yourself.

```js
await Scalev.prefill.save(
  {
    customer: {
      name: "Customer Name",
      phone: "08123456789",
      email: "customer@example.com"
    },
    destination: {
      address: "Jl. Contoh No. 1",
      subdistrictId: 9104,
      postalCode: "12250"
    }
  },
  {
    source: "checkout_form"
  }
);
```

Response example:

```json
{
  "saved": true
}
```

## `Scalev.diagnostics.get()`

Returns recent runtime diagnostics for debugging.

```js
const diagnostics = Scalev.diagnostics.get();
```

Response example:

```json
[
  {
    "level": "error",
    "code": "runtime_request_failed",
    "message": "Scalev runtime request failed.",
    "details": {
      "path": "/pages/pageUid/orders",
      "status": 422,
      "response": {
        "message": "customer.phone: can't be blank"
      }
    },
    "timestamp": "2026-06-01T08:00:00.000Z"
  }
]
```

Scalev editors display the Google conversion-action name with its Scalev trigger
as context. The trigger remains the stable API key, so changing a display label
does not change event identity or Purchase eligibility.


## Configured tracking interactions

In **Tracking**, assign provider assets under **Assets**, then select native events
or actual Google conversion actions under **Triggers**. Landing-page and checkout-flow
settings belong to that page version. Storefront, PayLink and LMS settings belong
to the store. Selected events fire when the interaction occurs; removing a selection stops it.
There are no trigger-level or per-event enablement switches.

The runtime installs SDKs automatically. Configured interactions activate only
when the public response contains a saved `tracking_config`. A `null` value keeps
the page on its existing legacy tracking path. An empty saved configuration sends
no configured events; it does not restore defaults. New pages materialize their
defaults at creation. Editor responses may resolve legacy defaults for editing
without activating them in the public runtime.

Preserve an event's `initialization: true` metadata when retaining an SDK
`PageView` default. Explicitly selected `PageView` events omit that marker and use
the provider's event call, including the configured parameters and interaction ID.
Use the editor response's `tracking_config_revision` when saving changes; a public
runtime response is not a source for editing revisions. Every request containing
`tracking_config` must also include `tracking_config_write_version: 1` beside it.
This capability confirms that your client preserves channel bindings, parameter
variants, initialization markers, and additional event metadata. It is separate
from the document's `schema_version: 1` and is not stored in the document. New-page
creation requires the capability but no previous-owner revision. Missing or
unsupported capabilities, or a stale revision, return HTTP 409. Update your client
and read the latest editor response before retrying. Once configuration is saved,
changes through legacy tracking fields also need the current revision; unchanged
legacy echoes remain compatible.

Migrated page, checkout-flow step, and storefront page-open selections can include
`legacy_document_server_only: true`. Preserve this marker when retaining a
selection. It keeps that event's server channel tied to a newly rendered document,
including its initial hydration, rather than a client-only mount or SPA navigation.
Browser delivery is unchanged. New selections omit the marker and retain their
configured server behavior. It is not a pause switch and does not apply to widget
clicks or form submissions.

Migrated Google Ads page-open selections on a page or checkout-flow step can
include `legacy_document_only: true`. It preserves their document-load timing
for both browser and server delivery. Retain it when editing the existing
selection. A newly selected Google Ads event or GTM data-layer event has no such
marker and runs on the configured page-open interaction, including client-side
navigation. Neither marker applies to widget clicks or form submissions.

Migrated events may contain `parameter_variants` with complete `vue_browser`,
`vue_server`, `html_browser`, and `html_server` parameter maps. Keep these maps
and all same-name channel bindings when saving a configuration. A present empty
map means no custom parameters for that path; an absent map uses `parameters`.
These maps preserve differences in the old renderers, including their treatment
of zero, false, empty values, and duplicate parameter rows. An intentional edit
updates only the edited binding's changed/deleted keys in its base map and existing
variants; it must not replace every variant with the displayed base map.

The runtime identifies the renderer actually serving the interaction. Compiled
Builder pages use HTML variants; a Vue fallback uses Vue variants, regardless of
the page's saved render mode. Configured native event intake sends
`tracking_renderer`. Checkout creation sends `metadata.tracking_renderer`; offer
acceptance sends top-level `tracking_renderer` for the actual offer renderer.
These values select stored parameters and do not expand the caller's permissions.
New orders freeze the renderer and form selections. Later order edits preserve
that snapshot. Older clients and historical snapshots without a renderer use Vue.

For configured form submissions, the runtime negotiates server delivery when
creating the order. A public response with saved configuration advertises
`tracking_form_delivery: "server_v1"`. The runtime copies this into
`metadata.tracking_form_delivery` for checkout creation, or top-level
`tracking_form_delivery` for offer acceptance. It stops its direct Meta, TikTok and
SnackVideo server sends only when the accepted order also returns
`tracking_form_delivery: "server_v1"` (inside `payment_order` for an offer).
This acknowledgment confirms who owns delivery; it does not confirm provider
acceptance or attribution. An empty saved selection still acknowledges ownership
and sends no events. Page and cart checkouts keep their compatible direct delivery
path when either value is absent. Checkout-flow offers do not have that legacy
direct path: their configured native server form events require the acknowledgment.
Keep compatible server support in place before enabling canonical offer editing
or migrating a flow. Browser events and Google Ads delivery remain separate.

`Scalev.checkout.createOrder` handles this exchange for your HTML page. Do not
supply or spoof the protocol field, or add a second native server send after order
creation. The browser uses the accepted order's interaction identity; server retries
reuse that identity and the frozen renderer-specific parameters. Browser events,
Google Ads, GTM and the store's Purchase rules keep their existing delivery paths.

Commerce hooks invoke the configured interactions after successful cart additions,
checkout starts and form submissions. You can invoke a configured interaction from
custom HTML on pages with a saved tracking configuration:

```js
const interactionId = crypto.randomUUID()
Scalev.analytics.trigger('widget_click', { value: 0, currency: 'IDR' }, {
  context: 'page/widget:contact-button',
  interactionId
})
```

Use the stable widget context saved in the page's `tracking_config`. The interaction
selects the configured provider events; it is not a provider event name. Reuse the
identity for retries or overlapping handlers for one interaction. A genuinely new
interaction needs a new identity. Standard runtime hooks already dispatch their
interactions, so custom handlers should not also send provider events directly.

Supported interaction keys are `page_open`, `product_view`, `search`, `cart_add`,
`checkout_start`, `form_submit`, `widget_click`, `payment_methods_opened`,
`payment_method_selected`, and `banner_click`. Only use interactions supported by
the current surface. Purchase is reserved for eligible server-confirmed orders.

The default GTM submission event retains the existing `form_submit` data-layer
contract: `scalev_event: 'order_created'`, `scalev_event_version: 2`, the order's
`transaction_id`, currency, gross-revenue value, and `scalev_is_probably_spam` flag.
The runtime supplies order values from the saved order. Removing that event from
the configured submission trigger stops the data-layer push.

Google selections reference an account-specific conversion action. Browser and
server delivery share the transaction identity and target the same action.
Remarketing is separate and still requires applicable permission and explicit feed
ID mapping. Missing feed mappings do not block conversion-action delivery.

Tracking uses current visit permission and never blocks checkout. A server-accepted
request does not prove Google ingestion, attribution or bidding use. Existing
`Scalev.analytics.track` integrations remain compatibility APIs; new integrations
should use configured interactions.
