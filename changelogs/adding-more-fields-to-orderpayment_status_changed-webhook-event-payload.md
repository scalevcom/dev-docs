---
title: Adding More Fields to `order.payment_status_changed` Webhook Event Payload
author: Abdurrahman Arroisi
hidden: false
published_at: '2025-07-10T07:09:38.414Z'
type: improved
---
We're adding more payment information on order.payment\_status\_changed webhook event, namely:

1. payment\_status
2. payment\_account\_id
3. epayment\_provider
4. payment\_method
5. sub\_payment\_method
6. financial\_entity
7. payment\_account\_holder
8. payment\_account\_number
9. transferproof\_url
10. pg\_payment\_info
11. pg\_reference\_id
12. pg\_paid\_info
13. payment\_status\_history: array of object