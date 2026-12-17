---
title: "Scalev CLI"
excerpt: "Install and update the CLI, sign in, switch businesses and work with Apps, Pages and email."
deprecated: false
hidden: false
metadata:
  robots: index
---
Use Scalev CLI to work from a terminal or a coding agent. Run `scalev` for a getting-started guide. Put the command group before the action, as in `scalev apps list` or `scalev pages list`.

## Install and check the CLI

Use Node.js 22 or later. Install the CLI once with npm.

```sh
npm install -g @scalev/cli@latest
scalev --version
scalev
```

With pnpm, use `pnpm add -g @scalev/cli@latest`. To run a command without a global install, try `npx @scalev/cli@latest apps --help`.

## Find a command

Run `scalev help` to see only the command groups. Add a group name to list its commands. Use `scalev help --all` for the full catalog, including standalone commands like `scalev update`.

```sh
scalev help
scalev help apps
scalev help pages
scalev help pages phone
scalev help apps list
scalev apps list --help
```

The last two commands show the same usage and API details. You can also use `-h`. Help works before sign-in and reads the API reference bundled with your installed release.

For an agent or script, `scalev help --json` returns a `groups` array with names and descriptions. Use `scalev help apps --json` to inspect the Apps commands, `scalev help pages phone verify --json` for one command or `scalev help --all --json` for the full catalog. The `commands` array includes usage, a summary and the API operations each command can use. Each operation includes its HTTP method, path, operation ID and full API description. Local commands have no API operations.

## Sign in and choose a business

```sh
scalev auth login
scalev auth
scalev apps list
scalev pages list
```

Approve the businesses and permissions in your browser. Return to the terminal to select a business if you approved several. Signing in leaves the current folder alone. Use `--no-open` to open the sign-in URL yourself on the same computer.

A general login asks for both Apps and Pages. To authorize just Apps or just Pages, start with `scalev apps setup` or `scalev pages setup` in a fresh profile. If you previously approved only Apps or only Pages, run `scalev auth login` again to grant the missing permissions. Updating the CLI leaves existing grants unchanged.

Add only the options you need to `scalev auth login`. Include all optional permissions you still need when you sign in again.

| Option | Additional access |
| --- | --- |
| `--with-page-tracking` | Manage pixels, tag containers and Google Ads destinations |
| `--with-logs` | Read Apps logs and follow live requests |
| `--with-secrets` | Manage Apps secret names and values |
| `--with-email` | Send email and manage senders and activity |

## Manage a session

| Command | What it does |
| --- | --- |
| `scalev auth` or `scalev auth status` | Check the account, email, profile, API and active business. |
| `scalev auth whoami --json` | Return identity and connected businesses for scripts. Keep this output private. |
| `scalev auth businesses` | List businesses. The asterisk marks the current one. |
| `scalev auth switch` | Choose an active business by number. Enter `0` to cancel. |
| `scalev auth switch BUSINESS_ID` | Save a new business for this profile. You can also supply `@username` or a unique name in quotes. |
| `scalev auth scopes` | Show the permissions the API reports for the selected business. |
| `scalev auth logout` | Revoke this browser session and remove its local profile. |

To try one command against a different authorized business, use `scalev pages list --business BUSINESS_ID`. This leaves your saved selection unchanged. To use a different account, give it a separate profile.

```sh
scalev auth login --profile work
scalev auth businesses --profile work
scalev auth switch BUSINESS_ID --profile work
scalev apps list --profile work --json
```

The default profile is `production`. Use `--profile NAME` on each command or set `SCALEV_PROFILE` in your shell. Keep profile files private. The CLI stores them under `~/.config/scalev` unless you set `SCALEV_CONFIG_HOME`.

Switching businesses leaves an Apps folder linked to its original project and business in `scalev.json`. Use `scalev apps link` to change that link deliberately. For a different business, you can also start in a fresh folder.

## Choose a command group

| Goal | Start here | Learn more |
| --- | --- | --- |
| Check your account or switch businesses | `scalev auth` and `scalev auth switch` | [Manage a session](#manage-a-session) |
| Find a project, clone source or build an app | `scalev apps list` and `scalev apps setup` | [Build an app](/docs/build-an-app) |
| Edit a landing page or checkout | `scalev pages list` and `scalev pages setup` | [Landing pages with the CLI](/docs/landing-pages-cli) |
| Send transactional email | `scalev email --help` | [Send transactional email](/docs/send-transactional-email) |
| Give a coding agent the official workflows | `scalev skill list` | [Scalev MCP connector](/docs/scalev-mcp-connector) |

Pages authoring supports **HTML Mode only**. Builder mode is deprecated. The [Apps and Pages command reference](/docs/scalev-cli-reference) maps CLI commands to API requests.

## Use scripts and coding agents

Use `--json` for structured output. Check the exit code and keep errors and progress on stderr separate from stdout. Use `scalev auth status --json` to check `signed_in`. In CI, supply a scoped [API key](/docs/authentication-with-api-key) as `SCALEV_API_KEY` through the environment. The key takes priority over a saved session and belongs to one business. Unset it before browser login, switching or logout. Never paste credentials into chat, terminal arguments or source files.

Both `scalev apps setup` and `scalev pages setup` install the corresponding skill. To install or refresh skills in an existing folder, run the commands you need.

```sh
scalev skill install scalev-apps
scalev skill install scalev-pages
scalev skill update
```

Add `--global` to install or update skills in your home directory. If you have `scalev-landing-pages`, first install the latest CLI with `npm install -g @scalev/cli@latest` and then run `scalev skill update`. The latest CLI recognizes both names. When you update an older Pages skill, the CLI backs up the old directory outside the skills folder and reports the backup path. A connected MCP client can discover the current names with `list_skills`.

## Update the CLI

```sh
scalev update --check
scalev update
scalev --version
```

The check reads the latest stable version from npm without sending Scalev credentials. The update command upgrades the matching global npm or pnpm installation when a newer release exists. Release-age settings can delay installation. If your CLI predates the update command, repeat the installation command above. If you still see the old version, use `which -a scalev` on macOS or Linux to check for multiple installations.

Interactive sessions check npm at most once per day for each installed version and print a notice on stderr. You decide when to upgrade. CI, piped output and JSON commands skip automatic checks. Set `SCALEV_NO_UPDATE_CHECK=1` to turn them off. The explicit `scalev update --check` command still works.

## Troubleshoot a command

- **Missing command group**. If you run `scalev list`, the CLI suggests `scalev apps list`, `scalev pages list` and `scalev skill list`. Run the command you intended.
- **Unknown command**. Run `scalev help` to find a command group, then try `scalev help apps` or `scalev help pages`. Use `scalev apps link` to link a project. If a documented command is missing, update the CLI.
- **Wrong business**. Check `scalev auth`, the active profile, `SCALEV_API_KEY` and any existing `scalev.json` link before changing anything.
- **Missing permissions**. Inspect `scalev auth scopes` and ask the business owner to confirm access. For browser sessions, sign in again with the options you need.
