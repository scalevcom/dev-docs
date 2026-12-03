---
title: More Fields on Webhook Events
author: Abdurrahman Arroisi
hidden: false
published_at: '2025-10-16T04:50:51.025Z'
type: added
---
We just added 2 more fields to `order.status_changed` and `order.payment_status_changed` events:

1. `customer`, object. The object will contain:
   1. `id`
   2. `email`
   3. `phone`
   4. `name`
   5. `confirmed_at`
   6. `created_at`
   7. `last_updated_at`
   8. `status`
2. `metadata`, object. The object will contain:
   1. `event_source_url`

We hope this addition will help you manage your orders data more easily.