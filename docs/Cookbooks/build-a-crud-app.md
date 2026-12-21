---
title: "Build a task list with SQLite"
excerpt: "Create a shared task list for a print shop. Save a task, find it in another tab, edit its quantity and delete it."
deprecated: false
hidden: false
metadata:
  robots: index
---

## What you will build

Build a task list for a print shop. Add `Print 100 invitations`, reload the page to see the saved task, change the quantity to 150, then delete the task when the order ships. Those four actions are **create, read, update, and delete** (CRUD).

## Before you start

Use Node.js 22 or later and [Scalev CLI](/docs/scalev-cli#install-the-cli). You can run the whole example locally before creating an app.

> Use sample data. Anyone who can open this demo can read, change, and delete every task. Keep it local or in a private Preview until you add sign-in and check permissions on the server.

## How it works

You'll start with the Scalev CLI's SQLite template and replace two files. Scalev serves your page as a static file. When the page calls `/api/tasks`, Scalev sends the request to a Durable Object called `App`. It runs your server code and stores tasks in its own [SQLite database](/docs/apps-database). Everyone who opens the app in the same environment shares one list.

## 1. Start with the SQLite template

Run these commands in a terminal. `scalev apps init` creates the starter locally. You’ll link it to a hosted app after testing.

```sh
mkdir task-list
cd task-list
scalev apps init --template sqlite
npm install
```

Keep the generated `scalev.json`. It points `worker` at `src/worker.js` and `assets` at `dist`, where Vite puts the built page. Scalev provisions the SQLite database and its binding. The default handler serves build files first and routes all other requests to `App.fetch`.

## 2. Create the task API

These routes belong to your app. The browser sends `POST` and `PATCH` requests with `Content-Type: application/json`. The examples below use `1` as the ID of the first task.

| Action | Request | JSON body | Result |
| --- | --- | --- | --- |
| Create | `POST /api/tasks` | `{"title":"Print 100 invitations"}` | `201` and the new task with its ID |
| Read | `GET /api/tasks` | None | `200` and up to 50 tasks, newest first |
| Update | `PATCH /api/tasks/1` | `{"title":"Print 150 invitations"}` | `200` and the updated task |
| Delete | `DELETE /api/tasks/1` | None | `204` with an empty body |

Replace `src/worker.js` with the following code. The constructor creates the table the first time the object starts. On later starts, `IF NOT EXISTS` keeps the existing table and its rows.

```js
import { DurableObject } from "cloudflare:workers";

export class App extends DurableObject {
  constructor(ctx, env) {
    super(ctx, env);
    ctx.storage.sql.exec(`
      CREATE TABLE IF NOT EXISTS tasks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL
      )
    `);
  }

  async fetch(request) {
    const sql = this.ctx.storage.sql;
    const { pathname } = new URL(request.url);
    const { method } = request;
    const list = pathname === "/api/tasks";
    const match = pathname.match(/^\/api\/tasks\/([1-9]\d*)$/);
    const id = match ? Number(match[1]) : null;
    const missing = () => Response.json({ error: "Task not found" }, { status: 404 });

    if (!list && !Number.isSafeInteger(id)) return missing();

    if (list && method === "GET") {
      const tasks = sql.exec("SELECT id, title FROM tasks ORDER BY id DESC LIMIT 50");
      return Response.json(tasks.toArray());
    }

    if (!list && method === "DELETE") {
      const result = sql.exec("DELETE FROM tasks WHERE id = ?", id);
      return result.rowsWritten ? new Response(null, { status: 204 }) : missing();
    }

    if ((list && method === "POST") || (!list && method === "PATCH")) {
      const type = request.headers.get("Content-Type")?.split(";")[0].trim().toLowerCase();
      if (type !== "application/json") {
        return Response.json({ error: "Send a JSON body." }, { status: 415 });
      }
      const body = await request.json().catch(() => null);
      const title = typeof body?.title === "string" ? body.title.trim() : "";
      if (!title || title.length > 100) {
        return Response.json({ error: "Enter a title of 1 to 100 characters." }, { status: 400 });
      }

      if (list) {
        const task = sql.exec(
          "INSERT INTO tasks (title) VALUES (?) RETURNING id, title", title
        ).one();
        return Response.json(task, { status: 201 });
      }

      const [task] = sql.exec(
        "UPDATE tasks SET title = ? WHERE id = ? RETURNING id, title", title, id
      ).toArray();
      return task ? Response.json(task) : missing();
    }

    return new Response(null, {
      status: 405,
      headers: { Allow: list ? "GET, POST" : "PATCH, DELETE" }
    });
  }
}
```

Follow a task through the queries in `this.ctx.storage.sql`.

- `INSERT` lets SQLite assign the ID. `RETURNING` gives the browser the saved row, including that ID.
- `SELECT` returns a cursor. Use `.toArray()` to turn its rows into a JSON list.
- `UPDATE` and `DELETE` use `WHERE id = ?` so they change only the selected task. If someone already deleted it, the server returns `404`.

Each `?` takes a separate argument to `sql.exec`. That keeps the SQL statement intact even when a title contains a quote, such as `Print O'Brien invitations`.

## 3. Add the browser form

Replace `index.html` at the root of the app. The page uses the ID from the API for **Save** and **Delete**. It puts each title in an input's `value` so the browser treats it as plain text.

```html
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <base href="/">
  <title>Print shop tasks</title>
  <style>
    body { max-width: 36rem; margin: 3rem auto; padding: 0 1rem; font: 1rem system-ui; }
    form { display: flex; gap: .5rem; margin: .75rem 0; }
    input, button { font: inherit; padding: .5rem; }
    input { min-width: 0; flex: 1; }
  </style>
</head>
<body>
  <h1>Print shop tasks</h1>
  <form id="add">
    <input aria-label="New task" placeholder="Print 100 invitations" required maxlength="100">
    <button>Add task</button>
  </form>
  <p role="status"></p>
  <div id="tasks"></div>
  <template id="row">
    <form>
      <input aria-label="Task title" required maxlength="100">
      <button value="PATCH">Save</button>
      <button value="DELETE" formnovalidate>Delete</button>
    </form>
  </template>

  <script type="module">
    const add = document.querySelector("#add");
    const tasks = document.querySelector("#tasks");
    const row = document.querySelector("#row");
    const message = document.querySelector("[role=status]");

    async function api(method, path, title) {
      const options = { method };
      if (title !== undefined) {
        options.headers = { "Content-Type": "application/json" };
        options.body = JSON.stringify({ title });
      }
      const response = await fetch(new URL(path, document.baseURI), options);
      if (response.status === 204) return;
      const data = await response.json().catch(() => null);
      if (!response.ok || !data) {
        throw new Error(data?.error || `Request failed (${response.status}). Reload the page.`);
      }
      return data;
    }

    async function load() {
      const list = await api("GET", "api/tasks");
      tasks.replaceChildren();
      message.textContent = list.length ? "" : "Add your first task.";
      for (const task of list) {
        const form = row.content.querySelector("form").cloneNode(true);
        form.querySelector("input").value = task.title;
        form.onsubmit = event => {
          event.preventDefault();
          save(form, event.submitter.value, `api/tasks/${task.id}`);
        };
        tasks.append(form);
      }
    }

    async function save(form, method, path) {
      const title = form.querySelector("input").value;
      try {
        await api(method, path, method === "DELETE" ? undefined : title);
        if (form === add) add.reset();
        await load();
      } catch (error) {
        message.textContent = error.message;
      }
    }

    add.onsubmit = event => {
      event.preventDefault();
      save(add, "POST", "api/tasks");
    };
    load().catch(error => { message.textContent = error.message; });
  </script>
</body>
</html>
```

The page builds URLs relative to `document.baseURI` so you can use the same code locally and on Preview. After a successful change, it reads the list again. A delete returns an empty response, so `api` skips JSON parsing for `204`.

## Test locally

From the app folder, start the local server.

```sh
scalev apps dev
```

Open [http://localhost:8792](http://localhost:8792). A new database shows **Add your first task.**

1. **Create** — Enter `Print 100 invitations` and choose **Add task**.
2. **Read** — Open the same URL in a second tab. You should see the same task. To see what the browser received, run this command in another terminal.

   ```sh
   curl http://localhost:8792/api/tasks
   ```

   In a fresh app, you'll see `[{"id":1,"title":"Print 100 invitations"}]`.

3. **Update** — Change the title to `Print 150 invitations` and choose **Save**. Refresh the other tab. The title changes and the ID stays the same.
4. **Delete** — Choose **Delete** and refresh the other tab. The list is empty again.

To check persistence, add another task. Stop the server with Ctrl+C, run `scalev apps dev` again, and refresh the page. Your task is still there because the CLI keeps local data in `.scalev/`. Restart the server the same way after editing the code.

## Deploy and verify

In the `task-list` folder, run `scalev apps setup`. Approve access in the browser if prompted. In the terminal, choose **Create a new app** and enter `Task List`, or select an existing app by name. Setup skips the starter menu because this folder already contains the SQLite project. Check the target with `scalev apps get` before deploying.

```sh
scalev apps setup
scalev apps deploy
scalev apps preview open
```

Expect an empty list on the first deployment. Local development, Preview, and Production each have their own database. Add a task in Preview and run `scalev apps preview fetch /api/tasks` to read it with your Scalev login. Deploy again to see that Preview keeps its rows.

## Before you publish

Add access checks to every route. Sign out of the app, keep your Preview access and confirm a direct `POST /api/tasks` fails without creating a task. Production visitors can call the API directly, even if you hide the buttons. [Publish the reviewed build](/docs/deploy-a-hosted-app#publish-to-production) only when these checks pass.
