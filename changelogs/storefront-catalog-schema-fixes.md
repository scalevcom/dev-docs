---
title: Storefront catalog schema fixes
author: ReadMe GitHub Action
hidden: false
published_at: '2026-05-09T05:13:00.000Z'
---
**The catalog count and product detail schemas now match their real response shapes.**

The public OpenAPI schema for the catalog count route now documents
`{ "total": number }`, and `GET /public/products/{slug}` now documents a
storefront product detail response instead of the public order schema.