---
title: "Build a real-time app with Durable Objects"
excerpt: "Give each chat room its own Durable Object with SQLite, WebSockets, and an alarm, then add a live room list and per-visitor rate limits."
deprecated: false
hidden: false
metadata:
  robots: index
---
Use this cookbook to build an app that many people use at once, such as a chat, a shared editor, or a live dashboard. Each chat room gets its own Durable Object, with its own SQLite database and its own WebSocket connections. Each room handles its own traffic, so the app scales as you add rooms.

## What you will build

A chat app where:

- Every room is a `ChatRoom` object, created the first time someone opens it.
- Browsers connect to their room over a WebSocket and get new messages as they're sent.
- Each room keeps its messages in SQLite, and an alarm clears old ones.
- Later sections add a live room list and a per-visitor rate limit, each in its own kind of object.

## Before you start

You need:

- A Scalev business on the Lite plan or higher, and the **Apps Update** and **Apps Deploy** permissions.
- Node.js 22 or later.
- Install the latest Scalev CLI with `npm install -g @scalev/cli@latest`.

## Create the app

In an empty folder, run `scalev apps setup`. Approve your business in the browser. In the terminal, choose **Create a new project**, enter **Chat** and pick **Real-time app with Durable Objects**.

```sh
scalev apps setup
npm install
scalev apps dev
```

Open `http://localhost:8792` in two browser windows. A message sent in one window appears in the other right away. Change the room name in one window to join a different room.

`scalev apps dev` keeps each room's data in `.scalev/`, so messages stay when you restart it.

## How it fits together

### Declare the classes in `scalev.json`

```json
{
  "version": 1,
  "build": "npm run build",
  "assets": "dist",
  "worker": "src/worker.js",
  "handler": "worker",
  "durableObjects": { "ROOMS": "ChatRoom" }
}
```

- `"handler": "worker"` serves build files first and sends all other requests to the worker file's default export.
- `durableObjects` binds the `ChatRoom` class as `env.ROOMS`.

### Send each room to its own object

```js
export default {
  async fetch(request, env) {
    const room = new URL(request.url).pathname.match(/\/api\/rooms\/([\w-]{1,64})$/);
    if (!room) return new Response("Not found", { status: 404 });
    return env.ROOMS.getByName(room[1]).fetch(request);
  },
};
```

The default export is stateless and can run close to each visitor. Each room stores its own data. `getByName` returns the object for that room, creating it on first use, and the request, including the WebSocket handshake, goes to that object.

### Keep messages and connections in the room

```js
import { DurableObject } from "cloudflare:workers";

export class ChatRoom extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    ctx.storage.sql.exec(
      "CREATE TABLE IF NOT EXISTS messages (id INTEGER PRIMARY KEY, body TEXT NOT NULL, at INTEGER NOT NULL)"
    );
  }

  async fetch(request) {
    if (request.headers.get("upgrade") !== "websocket") return Response.json(this.recent());
    const pair = new WebSocketPair();
    this.ctx.acceptWebSocket(pair[1]);
    pair[1].send(JSON.stringify({ type: "history", messages: this.recent() }));
    return new Response(null, { status: 101, webSocket: pair[0] });
  }

  recent() {
    return this.ctx.storage.sql
      .exec("SELECT body, at FROM messages ORDER BY id DESC LIMIT 50")
      .toArray()
      .reverse();
  }

  async webSocketMessage(socket, data) {
    const body = String(data).trim().slice(0, 2000);
    if (!body) return;
    const message = { body, at: Date.now() };
    this.ctx.storage.sql.exec("INSERT INTO messages (body, at) VALUES (?, ?)", message.body, message.at);
    for (const peer of this.ctx.getWebSockets()) peer.send(JSON.stringify({ type: "message", message }));
    await this.ctx.storage.setAlarm(Date.now() + 86_400_000);
  }

  async alarm() {
    this.ctx.storage.sql.exec("DELETE FROM messages WHERE at < ?", Date.now() - 86_400_000);
  }
}
```

- `this.ctx.acceptWebSocket` keeps the connection open even while the object sleeps between messages, so an idle room uses zero CPU time. Each new message wakes it and runs `webSocketMessage`.
- `this.ctx.getWebSockets()` lists every browser in this room, and only this room.
- Each message moves the room's alarm to a day later. When the room goes quiet, `alarm()` deletes the old messages.

In the browser, connect with a URL relative to the page, so the same build works on Preview, Production, and a custom domain:

```js
const socket = new WebSocket(new URL("api/rooms/lobby", document.baseURI));
socket.onmessage = (event) => console.log(JSON.parse(event.data));
socket.onopen = () => socket.send("Hello");
```

## Deploy and try it

```sh
scalev apps deploy
scalev apps preview open
```

Preview is private. `scalev apps preview open` gives your browser access for an hour. Open the link in a second window to chat with yourself. When it works, publish the build:

```sh
scalev apps publish --deployment DEPLOYMENT_ID
```

Use the `deployment_id` that `scalev apps deploy --json` prints. Preview and Production have separate rooms and data.

## Grow the app

### List the rooms

Use a separate object as a shared directory for the rooms. If your worker exports a class named `App`, Scalev creates the `env.APP` binding automatically. List only your additional classes in `durableObjects`.

```js
export class App extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    ctx.storage.sql.exec(
      "CREATE TABLE IF NOT EXISTS rooms (name TEXT PRIMARY KEY, last_at INTEGER NOT NULL, preview TEXT NOT NULL)"
    );
  }

  report(name, lastAt, preview) {
    this.ctx.storage.sql.exec(
      `INSERT INTO rooms (name, last_at, preview) VALUES (?, ?, ?)
       ON CONFLICT (name) DO UPDATE SET last_at = excluded.last_at, preview = excluded.preview`,
      name, lastAt, preview
    );
  }

  rooms() {
    return this.ctx.storage.sql
      .exec("SELECT name, last_at, preview FROM rooms ORDER BY last_at DESC LIMIT 100")
      .toArray();
  }
}
```

The room calls the directory's methods directly, and the worker serves the list. Store the room name on each WebSocket so the room can recover it when a message wakes it.

```js
// In ChatRoom.fetch, after acceptWebSocket:
pair[1].serializeAttachment({ room: new URL(request.url).pathname.split("/").pop() });

// In ChatRoom.webSocketMessage, after saving the message:
const { room } = socket.deserializeAttachment();
await this.env.APP.getByName("main").report(room, message.at, message.body.slice(0, 120));

// In the default export, before the room route:
if (new URL(request.url).pathname === "/api/rooms") {
  return Response.json(await env.APP.getByName("main").rooms());
}
```

One object handles about 1,000 requests a second, and every room reports to this one. In a busy app, have each room report at most every few seconds, for example by saving the last report time in the room's SQLite and using its alarm to send a report it held back. To update everyone's room list live, keep a WebSocket open to the directory too, and send each change to every socket in `this.ctx.getWebSockets()`.

### Limit each visitor

Give each visitor their own small object, keyed by IP address. Add it to `scalev.json`:

```json
"durableObjects": { "ROOMS": "ChatRoom", "LIMITS": "RateLimiter" }
```

```js
export class RateLimiter extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    ctx.storage.sql.exec("CREATE TABLE IF NOT EXISTS hits (at INTEGER NOT NULL)");
  }

  // Allows `limit` actions per `windowMs`.
  async take(limit, windowMs) {
    const now = Date.now();
    this.ctx.storage.sql.exec("DELETE FROM hits WHERE at <= ?", now - windowMs);
    const { count } = this.ctx.storage.sql.exec("SELECT COUNT(*) AS count FROM hits").one();
    if (count >= limit) return false;
    this.ctx.storage.sql.exec("INSERT INTO hits (at) VALUES (?)", now);
    await this.ctx.storage.setAlarm(now + 3_600_000);
    return true;
  }

  // Delete this visitor's data after an hour of inactivity.
  async alarm() {
    await this.ctx.storage.deleteAll();
  }
}
```

```js
// In the default export:
const ip = request.headers.get("cf-connecting-ip") ?? "unknown";
if (!(await env.LIMITS.getByName(ip).take(20, 60_000))) {
  return Response.json({ error: "Too many requests" }, { status: 429 });
}
```

Calls to your own Durable Objects are exempt from the [250-subrequest limit per HTTP request](/docs/deploy-a-hosted-app#limits).

### Show who's online

Store each browser's name on its WebSocket too. The attachment survives while the room sleeps:

```js
// In ChatRoom.fetch, after acceptWebSocket:
const url = new URL(request.url);
pair[1].serializeAttachment({ room: url.pathname.split("/").pop(), name: url.searchParams.get("name") });

// Anywhere in the room:
const people = this.ctx.getWebSockets().map((socket) => socket.deserializeAttachment().name);
```

Send the list to everyone when someone joins, and again from `webSocketClose(socket)`, leaving out the socket that closed.

## Good to know

- **Deploys keep your data.** Deploying, publishing, and rolling back update the code and preserve the rooms. Write schema changes that work on existing rows, such as `CREATE TABLE IF NOT EXISTS` and `ALTER TABLE ... ADD COLUMN`.
- **Removing a class keeps its data.** Its objects answer HTTP 410 until you add the class back. Scalev retains each class and its data under the original class name.
- **WebSockets count when they connect.** Each connection counts as one hosting request when it opens.
- **Taking Production offline stops the rooms.** Alarms stop running your code and WebSockets close. Publishing again brings the rooms back with their data.
- **This example is public.** Anyone with the link can join any room. Add authentication before you use it for anything private.

See [What your server code can use](/docs/build-an-app#what-your-server-code-can-use) for everything your Durable Objects can do, and [Limits](/docs/deploy-a-hosted-app#limits) for the limits that apply.


Use a native alarm for a room-specific reminder. For recurring work across rooms, use a [managed schedule](/docs/schedule-background-jobs) in the Worker and reach each room through its declared namespace.
