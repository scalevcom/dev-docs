---
title: Scale Apps with your own Durable Objects
slug: apps-durable-objects
type: none
created_at: 2026-12-12T19:00:00+07:00
privacy:
  view: public
---

**Apps can now run their own Durable Objects, with any number of objects per class, WebSockets, and alarms.**

Until now, every request that wasn't a file went to one `App` object, so every visitor shared one database. With CLI 0.8.0, set `"handler": "worker"` in `scalev.json` and declare your classes under `durableObjects`. Requests go to your worker's default export, which sends each one to the object it belongs to, such as one object per chat room, document, or customer.

- Every object has its own SQLite database, and objects run independently, so an app grows with the number of objects.
- Objects can accept WebSockets that stay open while the object sleeps, on Preview and Production.
- `this.ctx.storage.setAlarm()` runs an object's `alarm()` method later, for reminders and cleanup.
- Calls to your own Durable Objects don't count toward the 50 subrequests a request can make.
- `App` keeps working as before, and is available as `env.APP` when your worker exports it.

Update with `npm install -g @scalev/cli@latest`, and run `scalev init --template durable-objects` for a chat app that uses all of this. See [Scale with your own Durable Objects](/docs/build-an-app#scale-with-your-own-durable-objects) and the new cookbook, [Build a real-time app with Durable Objects](/docs/build-a-real-time-app-with-durable-objects).

`APP` is now a reserved secret name. A project that already has an `APP` secret keeps it, and its `App` class isn't bound as `env.APP` until you delete that secret.
