---
title: "Approve sensitive actions in OAuth apps"
excerpt: "Check whether to submit a request directly or open Scalev Auth for a one-time approval."
deprecated: false
hidden: false
metadata:
  robots: index
---

Users control verification in **Account Security → Sensitive activities** on Scalev Auth. Each choice applies across all dashboards, third-party apps, businesses and devices for that user. Only the user can change it in Auth. Your app checks the decision for each request and opens Auth when verification is required.

Business consent, member permissions and data filters still apply when the user turns verification off. Approval for a single request never changes a setting or grants new access.

## Choose the permissions

Choose **Sign-in only** or **Sign-in and background integration** when you register your OAuth app in **Settings → Developers → OAuth Apps**. Request only the permissions you need. Each sensitive permission has its own switch and starts with verification on.

| Action | Sensitive permission | Also request | Protected request |
| --- | --- | --- | --- |
| Export orders | `order:export` | `order:list` | `POST /v3/downloads` with `kind: "orders"` |
| Export customers | `customer:export` | `customer:list` | `POST /v3/downloads` with `kind: "customers"` |

The list permission alone cannot authorize an OAuth export. Use the same flow for a retry with `retry_of`. Checking status and retrieving an already approved file do not start another export.

If you use [background OAuth](/docs/authorization-with-o-auth), add sign-in and obtain new business consent before requesting these exports. A background installation token receives HTTP `403` with `interactive_login_required` for a new order or customer export. Keep other background jobs on their existing credentials. API keys have a separate authorization model.

## Sign in a member

1. Register an exact HTTPS callback such as `https://reports.example.com/oauth/callback`. Keep your client secret and OAuth tokens on your server.
2. Open `https://auth.scalev.com/oauth/login` with `response_type=code`, your `client_id`, `redirect_uri`, `scope`, a random `state`, a random `nonce`, an S256 PKCE `code_challenge` and `code_challenge_method=S256`. Put `openid` first. For customer exports, use `openid customer:list customer:export`. The user chooses a business. An authorized member must consent to the requested permissions.
3. Check the callback state and issuer. Exchange the code within one minute at `POST https://api.scalev.com/v3/delegated/token` with HTTP Basic client authentication, `grant_type=authorization_code`, `code`, `redirect_uri` and `code_verifier`. Verify the ID token signature using `GET /v3/delegated/jwks`, and check the issuer, audience, expiration, issue time, subject and nonce.
4. Call `https://api.scalev.com` from your backend with `Authorization: Bearer <access_token>`. Keep the same signed-in session and business throughout the operation. Use the refresh grant at the same token endpoint when needed and save the rotated refresh token.

## Ask for export access on demand

If users can use your app without exporting, defer that permission until they choose to download.

1. Register both permissions. Send `scope=openid customer:list` and `optional_scope=customer:export` at sign-in. Use space-separated values for multiple scopes. Keep the two lists distinct. Auth includes an optional scope only if the selected business already approved it.
2. Check the token response's `scope` and the member's effective permissions from `GET /v3/delegated/profile`. Existing consent lets the user continue. If the current role lacks list access, hide the action.
3. When the user chooses **Export customers** and the token lacks `customer:export`, start a new sign-in request for the same `b_uid`. Keep the original permissions and add `customer:export` to `scope`. Remove it from `optional_scope`. Use fresh state, nonce and PKCE values. An authorized member approves the additional access once for the business.
4. On cancellation keep the existing session and stop the export. On success verify the same user, business and new scope before switching sessions. Then check the specific request as described below.

For order exports use `order:list` and `order:export`. Business consent and the individual user's verification choice remain independent.

## Check each sensitive request

Build the final request once and keep its body unchanged. Before submitting it, send the method, path and body to `POST /v3/delegated/approval`. For example, to export orders, send the following JSON.

```json
{
  "method": "POST",
  "path": "/v3/downloads",
  "body": {
    "kind": "orders",
    "action_id": "0d922339-e800-4bc3-a0ad-823204b73748",
    "filters": {"type": "complete", "tz": "Asia/Jakarta"}
  }
}
```

- If the response is `{"required":false}`, submit the original request directly without an approval header.
- If the response is `{"required":true,"request":"…","secret":"…"}`, open the Auth popup. Submit the original request only after successful verification.
- Stop on a failed check or an unexpected response. The API rechecks the permission and current preference when you submit. Never cache a decision or offer your own verification switch. If the user turns verification back on before submission, the API rejects a direct request.

## Complete the Auth popup

1. Open a popup from your registered origin. For the example app, use `https://auth.scalev.com/login/approve?dashboard_origin=https%3A%2F%2Freports.example.com`. The parameter is the exact opener origin, without a path. Keep the opener connected. If the browser blocks the popup, show a button to open it.
2. Accept a message only when `event.origin` equals your configured Auth issuer and `event.source` equals the popup window. Check both on every message.
3. On `scalev.approval.ready`, send the ticket once using the exact issuer as the target origin.

```js
popup.postMessage(
  {type: "scalev.approval.start", request: ticket.request, secret: ticket.secret},
  "https://auth.scalev.com"
)
```

4. On `scalev.approval.done`, read the nonempty `event.data.grant` and pass it to your backend. Send the original method, path and inner JSON body with `X-Scalev-Approval: <grant>`. The ticket and the resulting grant are each single-use and expire after 90 seconds. The user has five minutes to complete an opened prompt.
5. Stop on `scalev.approval.cancel`, a closed popup, a timeout or a session change. Clean up message listeners and close the popup. Keep secrets and grants out of URLs, persistent browser storage and logs. Only Scalev Auth should collect verification codes, passwords or passkeys.

After the user approves the order export, submit the same body with the grant.

```http
POST /v3/downloads
Content-Type: application/json
X-Scalev-Approval: <grant>

{
  "kind": "orders",
  "action_id": "0d922339-e800-4bc3-a0ad-823204b73748",
  "filters": {"type": "complete", "tz": "Asia/Jakarta"}
}
```

The API returns `202` with a download ID. Check `GET /v3/downloads/{id}` and retrieve the prepared file at `GET /v3/downloads/{id}/file`. Keep the same app, user and business. If a response is lost, repeat the approval check and reuse the same action ID. To retry a failed or expired job, use a new action ID and set `retry_of` to the original download ID.

If the API rejects an approval, check the session, scopes and user permissions. Start a new approval check for the unchanged request when appropriate. Never retry with a different credential to skip confirmation.
