---
title: Order search field selection
author: ReadMe GitHub Action
hidden: false
published_at: '2026-05-06T10:11:14.000Z'
---
**Order list searches can now target one explicit searchable field per request.**

Order list search now accepts `search_field` so clients choose one searchable
order column per request. When omitted, `search_field` defaults to `order_id`.