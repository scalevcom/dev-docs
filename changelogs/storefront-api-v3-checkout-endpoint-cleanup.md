---
title: Storefront API v3 checkout endpoint cleanup
author: ReadMe GitHub Action
hidden: false
published_at: '2026-05-10T10:17:43.000Z'
---
**Storefront checkout now has one canonical endpoint for each authentication mode.**

Storefront API v3 checkout order creation now uses one endpoint per
auth mode: `POST /v3/stores/{store_id}/public/checkout` for public checkout
and `POST /v3/stores/{store_id}/customers/me/checkout` for authenticated
customers. The deprecated v3 compatibility checkout paths were removed from
the contract. Direct checkout items now use an explicit typed union for
variants and bundle price options, and the same item source model is used by
shipping options, checkout summary, and final order creation.