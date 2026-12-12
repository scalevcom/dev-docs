---
title: Open a private Apps Preview from the CLI, scripts, and CI
slug: open-private-apps-preview-from-cli
type: none
created_at: 2026-12-12T18:00:00+07:00
privacy:
  view: public
---

**Coding agents, scripts, and CI jobs can now open a private Apps Preview with your Scalev login or API key, without the project's access code.**

CLI 0.7.0 adds three commands. `scalev preview open` opens Preview in your browser with a link that works once, `scalev preview fetch PATH` calls a page or API route and prints the response, and `scalev preview token` prints a one-hour token for the `X-Scalev-Preview-Access` header. They need the `hosted_app:deploy` scope, which CLI logins already have. See [Open Preview from the CLI](/docs/deploy-a-hosted-app#open-preview-from-the-cli).

The new [Open a private Preview](/reference/createhostedpreviewaccess) endpoint returns the same token and single-use link for your own tools.

People you share Preview with now enter an **access code** (**Kode akses**). Share links use the `preview_code` parameter, and links you already sent keep working until you choose **Ganti kode akses** (Reset access code), which also revokes every CLI token and login link.
