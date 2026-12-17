---
title: "Get started with Scalev CLI"
excerpt: "Install Scalev CLI, explore commands without signing in, then list apps and pages for your business."
deprecated: false
hidden: false
metadata:
  robots: index
---
Use Scalev CLI from your terminal, a script or a coding agent. You can deploy an app, save a landing page draft, send a transactional email or manage the skills your agent uses. Start by listing what you already have. You can do that from any folder.

## Install the CLI

You need Node.js 22 or later. Check your Node.js version, install the latest release and verify which version runs.

```sh
node --version
npm install -g @scalev/cli@latest
scalev --version
scalev help
```

If you use pnpm, install with `pnpm add -g @scalev/cli@latest`. For a single command without a global install, use `npx @scalev/cli@latest help`. You can replace `scalev` at the start of any example with `npx @scalev/cli@latest`.

## Find a command

Run `scalev` for the getting-started guide or `scalev help` to see only the command groups. Help works before sign-in. Put the group before the action, as in `scalev apps list`.

| Group | What you can do | Try it |
| --- | --- | --- |
| `apps` | Create projects, work locally, deploy to Preview and release to Production | `scalev help apps` |
| `pages` | Edit HTML Mode landing pages and checkouts, validate drafts and publish saved versions | `scalev help pages` |
| `auth` | Check your sign-in email, active profile, business and permissions | `scalev help auth` |
| `email` | Send transactional messages, verify sender domains and inspect delivery events | `scalev help email` |
| `skill` | Find, install and update workflows for coding agents | `scalev help skill` |

Add more words to narrow the results. These examples only show help, even for commands that would change data.

```sh
scalev help pages
scalev help pages phone
scalev help pages phone verify
scalev pages phone verify --help
```

The last two forms are equivalent. You can also use `-h`. Use `scalev help --all` to include every public command, including standalone commands such as `scalev version` and `scalev update`.

If you leave out the group, the CLI can suggest several commands. For example, running `scalev list` prints the following choices and stops.

```text
Which command did you mean?
  scalev apps list
  scalev pages list
  scalev skill list
```

If you meant to list your projects, run `scalev apps list`. For a unique match such as `scalev link`, the CLI points directly to `scalev apps link`.

## Sign in and make a first request

```sh
scalev auth login
scalev auth
scalev apps list
scalev pages list --page-size 5
```

1. Approve the businesses and permissions in your browser. General sign-in requests Apps and Pages access.
2. Return to the terminal. If you approved several businesses, choose one. If you approved just one, the CLI selects it.
3. Check the account and business shown by `scalev auth`. The two list commands read projects and pages without creating a project, linking this folder or publishing anything.

If you only need Apps or Pages, you can start with `scalev apps setup` or `scalev pages setup` in a fresh profile. These guided commands ask for access to the chosen group and help you prepare a local folder.

**Your account email and transactional email are separate.** Use `scalev auth whoami` to check which account signed in. To send mail for a business, request the optional email permissions with `scalev auth login --with-email`. See [accounts and permissions](/docs/scalev-cli-auth).

## Read the results

The CLI shows lists as tables and individual results as labeled fields. When a table is too wide for your terminal, the CLI shows each row as a separate record. Nested results such as validation errors appear under their own headings.

For example, `scalev pages list --simplified` can show the following pages.

```text
Name          Status     Page ID  Slug    Store ID  Unique ID
Summer sale   Published  81       summer  42        pg_81
New arrivals  Draft      92       new     42        pg_92
```

Use the numeric **Page ID** with `scalev pages get 81`. If you see a cursor below the table, repeat your list command with the displayed flag and token. Keep the same filters.

Add `--json` to request structured output for a script or coding agent. Piping the result alone keeps the human-readable format.

```sh
scalev pages list --json | jq -r '.data[].name'
```

## Choose your next task

| I want to… | Start here |
| --- | --- |
| Work on an app, page or email | [Follow a CLI workflow](/docs/scalev-cli-workflows) |
| Switch the active business or use two accounts | [Manage profiles and businesses](/docs/scalev-cli-auth) |
| Run a script or give a coding agent the official skills | [Scripts, CI and coding agents](/docs/scalev-cli-automation) |
| Look up flags and arguments | [Command reference](/docs/scalev-cli-commands) |
| Check the HTTP method, path or request body | [CLI to API mapping](/docs/scalev-cli-reference) |
| Resolve a sign-in, permission or deployment error | [Troubleshoot the CLI](/docs/scalev-cli-troubleshooting) |

## Update the CLI

```sh
scalev update --check
scalev update
scalev --version
```

The first command checks npm without installing anything. The second upgrades the current global npm or pnpm installation if a newer stable release is available. The last command confirms what your shell runs. Updating leaves your saved permissions unchanged.

Interactive terminals can show a notice on stderr at most once a day per installed version. The CLI waits for you to run the update. CI, piped output and JSON mode skip automatic checks. Set `SCALEV_NO_UPDATE_CHECK=1` to turn off notices. You can still run `scalev update --check`.

If your installation predates `scalev update`, repeat the [installation command](#install-the-cli) with the package manager you used originally. To refresh installed agent skills separately, run `scalev skill update`.
