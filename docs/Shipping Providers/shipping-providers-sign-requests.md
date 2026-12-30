---
title: "Sign requests"
excerpt: "Sign and verify Shipping Providers API requests with Ed25519 HTTP message signatures."
deprecated: false
hidden: false
metadata:
  robots: index
---

Scalev and your plugin sign every request to each other. Both directions use [HTTP message signatures (RFC 9421)](https://www.rfc-editor.org/rfc/rfc9421) with a [`Content-Digest` (RFC 9530)](https://www.rfc-editor.org/rfc/rfc9530), and the same rules.

## Rules

| Part | Rule |
| --- | --- |
| Algorithm | `ed25519` only. |
| Always covered | `@method`, `@target-uri`, and `content-digest`. |
| Covered when the request has them | `content-type`, `scalev-connection-id`, and `idempotency-key`. |
| `content-digest` | `sha-256` of the exact body bytes. An empty body has a digest too. |
| `created`, `expires` | Unix seconds, at most 300 seconds apart. Scalev allows 60 seconds of clock difference. |
| `nonce` | 16 to 200 random characters, used once. |
| `keyid` | You send `<your provider ID>:<your key ID>`. Scalev sends the key ID shown on your **Shipping plugin** page. |
| `tag` | `scalev-fulfillment-v1`. |

`@target-uri` is the full public address with its query string, such as `https://shipping.example/v1/shipments/…?cursor=…`. Behind a proxy, build it from your registered `service_origin`, not from the internal host.

When you repeat a request, keep its event ID or idempotency key and sign it again. Use a fresh nonce for each attempt.

## Check a request from Scalev

1. Find the key by `keyid`. Refuse a key you do not know.
2. Check that every required part is covered, and that `tag`, `created`, and `expires` are valid.
3. Verify the signature and the digest before you parse the body.
4. Refuse a nonce you have seen. Store each nonce until its `expires` time has passed by 60 seconds.
5. Take the merchant from `Scalev-Connection-Id`. Never take it from the body, a tracking number, or a phone number.

Answer `401` when any of these fail.

Use an HTTP message signature library that supports Ed25519. Use the original request bytes for the digest. For a GET without a body, hash the empty byte string. Reject requests that repeat a signature parameter, present multiple signatures or use a different algorithm.

## Signed example

Use this message to check your own implementation. It uses the public Ed25519 test key from RFC 9421, Appendix B.1.4. Never use that key for a real plugin.

Use this Base64 public key to check the signature.

```text
JrQLj5P/89iXES9+vFgrIy29clF9CC/oPPsw3c5D0bs=
```

This example shows a cancellation request from Scalev.

```http
POST /v1/shipments/0199f0c2-7a10-7b52-9c33-1d2e3f405162/cancel
Host: shipping.example
Content-Type: application/json
Scalev-Connection-Id: 0199f0c2-5d7e-7c3a-8a51-0f6a7c1b2d3e
Idempotency-Key: cancel_0199f0c2-8b21-7d63-ad44-2e3f40516273
Content-Digest: sha-256=:s0OlFILniBsSoSY4fgh5FchOLA4SXYpZ9el8qGvdOhM=:
Signature-Input: scalev=("@method" "@target-uri" "content-digest" "content-type" "scalev-connection-id" "idempotency-key");created=1798340400;expires=1798340520;nonce="dGVzdC1ub25jZS1mb3ItZG9jcw";alg="ed25519";keyid="scalev_example";tag="scalev-fulfillment-v1"
Signature: scalev=:eqqRJZV0wOxkmjfTP3yl1lwhO9PM3zzS+wg57Sh6O75Hm5p2fPlgj6oV237IbnAR6vFh72nf3wjQmu7eS3XYBA==:

{"connection_id":"0199f0c2-5d7e-7c3a-8a51-0f6a7c1b2d3e","provider_shipment_id":"ps_90211","reason":"merchant_request"}
```

Use these exact bytes for the signature base. Put a line feed between lines and omit the final line feed.

```text
"@method": POST
"@target-uri": https://shipping.example/v1/shipments/0199f0c2-7a10-7b52-9c33-1d2e3f405162/cancel
"content-digest": sha-256=:s0OlFILniBsSoSY4fgh5FchOLA4SXYpZ9el8qGvdOhM=:
"content-type": application/json
"scalev-connection-id": 0199f0c2-5d7e-7c3a-8a51-0f6a7c1b2d3e
"idempotency-key": cancel_0199f0c2-8b21-7d63-ad44-2e3f40516273
"@signature-params": ("@method" "@target-uri" "content-digest" "content-type" "scalev-connection-id" "idempotency-key");created=1798340400;expires=1798340520;nonce="dGVzdC1ub25jZS1mb3ItZG9jcw";alg="ed25519";keyid="scalev_example";tag="scalev-fulfillment-v1"
```

Use a fixed test clock at `1798340400` for this example. Keep time validation enabled.

## When Scalev refuses your request

Use the error code in a `401` response to diagnose the request.

| `error_code` | Cause |
| --- | --- |
| `missing_signature` | There is no `Signature-Input` header. |
| `invalid_signature_input` | The header does not follow the rules above. |
| `missing_component` | A required part is not covered. |
| `missing_signature_parameter` | `created`, `expires`, `nonce`, `keyid`, or `tag` is missing or wrong. |
| `unsupported_algorithm` | `alg` is not `ed25519`. |
| `invalid_nonce` | The nonce is not 16 to 200 characters. |
| `invalid_lifetime` | `expires` is not 1 to 300 seconds after `created`. |
| `signature_not_yet_valid`, `signature_expired` | Your clock is wrong, or the request arrived too late. |
| `unknown_key` | The provider ID or key ID is not in your live manifest. |
| `invalid_signature` | The signature does not match. Usually the address or a covered header differs from what you signed. |
| `digest_mismatch` | The body changed after you signed it. |
| `nonce_reused` | You sent the same signature twice. |

A `403` with `provider_restricted` means Scalev stopped your plugin. Contact Scalev instead of repeating the request.
