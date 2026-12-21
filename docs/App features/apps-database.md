---
title: "SQLite and Durable Objects"
excerpt: "Choose a shared database for your app or separate data by room, document or customer. Understand which data survives a release."
deprecated: false
hidden: false
metadata:
  robots: index
---

Every Durable Object has its own SQLite database. Scalev creates the storage with the object. Start with the default `App` object when visitors share data, like one task list for a print shop. Use separate objects when each room or document needs its own state.

## Read and write SQLite data

SQLite is built into each Durable Object. You don’t need to create a database in the dashboard.

- **Apps AI** — Open your app and choose **Buka Apps AI**. Ask it to “Save tasks in the default `App` Durable Object using SQLite. Show the saved tasks when I reload the page.”
- **Scalev CLI** — In an empty folder, run `scalev apps setup`. Select or create an app, then choose **Server with SQLite** from the [CLI starter menu](/docs/build-an-app#choose-a-cli-starter). To try it locally before linking an app, follow the [task list cookbook](/docs/build-a-crud-app).
- **Existing code** — Keep your project files and [configure your Worker](/docs/apps-runtime#use-an-existing-codebase) in `scalev.json`.

With the default [handler](/docs/apps-runtime#use-an-existing-codebase), requests that miss your static files reach the same `App` object. In a method of that class, use `this.ctx.storage.sql`.

```js
const sql = this.ctx.storage.sql
sql.exec("CREATE TABLE IF NOT EXISTS tasks (id INTEGER PRIMARY KEY, title TEXT NOT NULL)")
sql.exec("INSERT INTO tasks (title) VALUES (?)", "Print 100 invitations")
const tasks = sql.exec("SELECT id, title FROM tasks ORDER BY id").toArray()
```

Run the insert only when a user creates a task. Check their permissions first. Bind user input with `?` parameters. Keep images and PDFs in [file storage](/docs/store-app-files) and save the file key with the row.

## Plan for releases

| Where you run code | Where records live |
| --- | --- |
| `scalev apps dev` | On your computer under `.scalev/` |
| Preview | In that app’s Preview database |
| Production | In that app’s Production database |

A deployment changes code without copying rows between environments. A rollback also keeps current data. A rollback cannot undo a destructive schema change. Add compatible columns first, update the code to use them and keep the old schema readable until you no longer need the previous build. Test against existing rows in Preview before publishing.

## Scale with your own Durable Objects

One Durable Object handles about 1,000 requests a second. When one shared `App` would be too busy, or you need WebSockets per room, give each room, document, or customer its own object. Objects run independently, so the app grows with the number of objects.

Set `handler` to `worker` and declare your binding in [`scalev.json`](/docs/apps-runtime#use-an-existing-codebase). Keep the other settings and IDs for your app.

```json
{
  "version": 1,
  "worker": "src/worker.js",
  "handler": "worker",
  "durableObjects": { "ROOMS": "ChatRoom" }
}
```

In the Worker, route a request to `env.ROOMS.getByName(room)` after checking access to that room. Export the `ChatRoom` class from your Worker entry file. The [chat cookbook](/docs/build-a-real-time-app-with-durable-objects) includes the class and the request handler.

- **Bindings.** Each name in `durableObjects` becomes a binding, such as `env.ROOMS`. Binding names use capital letters, digits, and underscores. `APP`, `VIBE_APP`, `ASSETS`, `AI`, `EMAIL`, `FILES`, and names that start with `SCALEV_` are reserved. Give each binding and secret a distinct name.
- **Objects.** `env.ROOMS.getByName(name)` returns the object for that name, and creates it the first time. `idFromName`, `newUniqueId`, `idFromString`, and `get` work too. Inside an object, `this.ctx.id.name` is its name.
- **Data.** Every object has its own SQLite database, holding up to 10 GB. Deploying, publishing, and rolling back keep it.
- **Calls.** Call an object's methods directly, such as `room.post(message)`, or forward the request with `fetch`. Objects can call each other the same way.
- **Recurring tasks.** Use [managed schedules](/docs/schedule-background-jobs) for periodic work across the app. Each object keeps its own alarm for object-specific events.
- **Alarms.** `this.ctx.storage.setAlarm(time)` runs the object's `alarm()` method later, for reminders, cleanup, and retries. Each object has one alarm, so keep the next time you need and set the alarm to the earliest one.
- **WebSockets.** Answer the upgrade inside an object with `this.ctx.acceptWebSocket(socket)`, and handle `webSocketMessage(socket, message)` and `webSocketClose`. Connections stay open while the object sleeps between messages.
- **Removing a class.** If you remove a class from `durableObjects`, its objects answer HTTP 410 and keep their data. Add the class back, or roll back to a build that has it, and the data returns. Scalev retains each class and its data under the original class name.
- **Taking Production offline** stops your objects too: their alarms stop running your code, and their WebSockets close. Publishing again brings them back with their data.
- **In the Apps AI draft**, a branch can have up to 1,000 objects across all classes.

`scalev apps dev` runs your Durable Objects on your computer along with `App`, SQLite, and file storage.

## Try a cookbook

[Build a task list with SQLite](/docs/build-a-crud-app) for one shared object or [build a real-time chat app](/docs/build-a-real-time-app-with-durable-objects) for one object per room.
