---
title: "Scripts, CI and coding agents"
excerpt: "Run unattended checks, configure scripts and install or update coding skills for Apps, MCP servers and landing pages."
deprecated: false
hidden: false
metadata:
  robots: index
---

Use the CLI when your script or agent needs access to files on your machine. Use the [Scalev MCP connector](/docs/scalev-mcp-connector) when an assistant needs remote API access. Each connection uses its own authorization. Check the selected business in both before moving between them.

## Discover commands without running them

The installed CLI bundles its command reference. Help works without credentials. Start with the smallest result that answers your question.

| Command | Result |
| --- | --- |
| `scalev help --json` | A `groups` array of names and descriptions |
| `scalev help apps --json` | Commands and notes for Apps |
| `scalev help pages phone --json` | Only the phone verification commands |
| `scalev help apps list --json` | Usage, summary and API details for one command |
| `scalev help --all --json` | Every public command, including local workflows and standalone commands |

Group and command help return `topic`, `commands` and `notes`. Each command includes `command`, `usage`, `summary` and an `operations` array. An operation includes `operationId`, `method`, `path`, `summary` and `description`. A workflow can use several endpoints. An empty array means the catalog has no direct API mapping for the command. Guided setup can still sign in or make requests.

This example uses `jq` to show the API request for `scalev apps list` from the CLI’s built-in help.

```sh
scalev help apps list --json | jq -r '.commands[].operations[] | "\(.method) \(.path)"'
```

The command prints the following request.

```text
GET /v3/hosted-apps
```

## Script setup

Interactive prompts run in a terminal. JSON mode and non-interactive sessions skip the menus. For scripts with a known target, `scalev auth login --business BUSINESS_ID` signs in to that business through the browser and returns control to the script. Use `scalev apps init --template static` to create starter files separately. In a folder with `scalev.json`, use `scalev apps link --app APP_ID` to select a known app or `scalev apps create --name "Editorial CMS"` to create one. For unattended deployments, use a [restricted API key](/docs/deploy-a-hosted-app#deploy-from-ci).

## Run an unattended check

In CI, inject a restricted [business API key](/docs/authentication-with-api-key) into `SCALEV_API_KEY` for the job that needs it. A script that only lists apps needs `hosted_app:list`. Install the CLI on the runner with `npm install -g @scalev/cli@latest` before starting the job step that uses the key. Never include the key in a command, repository or job log.

This Bash example checks that the key is present and runs a read-only request. It stops on failure and prints only the number of apps in the response. It requires `jq`.

```bash
set -euo pipefail
: "${SCALEV_API_KEY:?Supply a restricted business API key}"
scalev apps list --json | jq -e '.data | length'
```

When using a personal profile, check the session before running a script. `scalev auth status --json` can return a successful exit code with `signed_in` set to `false`. This example also checks that the active business matches the one you expect.

```bash
set -euo pipefail
scalev auth status --profile work --json |
  jq -e --arg expected "BUSINESS_ID" '.signed_in and .business.unique_id == $expected' >/dev/null
scalev pages list --profile work --business BUSINESS_ID --page-size 10 --json
```

Replace both occurrences of `BUSINESS_ID` with the same ID. Leave `SCALEV_API_KEY` unset to use the saved profile. To check a linked app before deployment, also verify its `scalev.json` and run `scalev apps get --json` in that folder.

## Handle results and retries

- Put flags after the command. For scripts, supply explicit IDs and filenames. Guided setup requires an interactive terminal. Browser login still needs a person even with `--no-open`.
- Add `--json` to any command whose output you parse, including commands piped to `jq`. Without this flag, lists, details and validation results use a human-readable format. Check the exit status before consuming stdout. In JSON mode, an error can also produce an object on stdout. Keep progress and diagnostics on stderr separate.
- For a Preview API, `scalev apps preview fetch /api/items --json` returns the HTTP status, headers and body. The body is a string. Use `jq '.body | fromjson'` to parse a JSON body. In text mode the CLI formats JSON responses and passes through other content such as HTML or binary files.
- Inspect the response shape for each command. A list can contain `data` and pagination fields. For `scalev pages list`, pass a returned `next_cursor` as `--next-cursor TOKEN`, keeping the same filters. For `scalev email logs` and `scalev apps versions`, use `--cursor TOKEN`.
- Failed page validation can return `valid: false` with a nonzero exit status. Inspect the validation result before saving. After an interrupted write, inspect the remote state first. For a retry of the same deployment or email, use the original `--idempotency-key`.
- Add `--yes` only after approving the exact target and action. Commands can write data without that flag. Keep Production releases, live checkout submissions and real email sends behind explicit approval.

## Configure the environment

| Variable | Purpose |
| --- | --- |
| `SCALEV_PROFILE` | Default saved profile. Override with `--profile NAME`. |
| `SCALEV_CONFIG_HOME` | Private directory for profiles and the update cache. |
| `SCALEV_API_KEY` | Business credential that takes priority over browser profiles. |
| `SCALEV_NO_UPDATE_CHECK` | Set to `1` to silence automatic update checks. |
| `SCALEV_PAGE_API_KEY` | Key for a published page. Use with the public page UID and `--origin` for `pages runtime`. |
| `SCALEV_GUEST_TOKEN` | Resume the same guest cart. |
| `SCALEV_CHECKOUT_INTENT_TOKEN` | Update a specific checkout intent. |

Keep JSON results private. They can contain account details, customer data, temporary Preview access, guest tokens and checkout intent tokens. See [page runtime requests](/docs/landing-pages-cli#call-the-page-runtime) for the difference between a business request and a buyer request.

## Install skills for your agent

A skill gives the agent instructions for a workflow. It grants no business permissions. Guided setup installs the corresponding skill in your Apps or Pages project. From an existing folder, choose the command you need.

| Goal | Command |
| --- | --- |
| List the public catalog | `scalev skill list` |
| Install the bundled Apps skill offline | `scalev skill install` |
| Install the current Apps skill | `scalev skill install scalev-apps` |
| [Host an MCP server](/docs/host-an-mcp-server) and [sell skill access](/docs/sell-mcp-skills) | `scalev skill install scalev-apps-mcp` |
| Install the HTML Mode landing page and checkout skill | `scalev skill install scalev-pages` |
| Install all official skills | `scalev skill install --all` |
| Refresh skills already installed in this folder | `scalev skill update` |
| Refresh skills installed in your home directory | `scalev skill update --global` |

Guided Apps setup, `scalev apps init`, `scalev apps link` and `scalev apps git clone` install the bundled Apps skill. Named installs and updates use [the public catalog](https://github.com/scalevcom/skills). You can update skills independently of the CLI.

App skills live under `.agents/skills/` and `.claude/skills/`. Add `--global` to install or update in your home directory. A global update leaves individual app copies alone. Keep personal customizations outside the managed folders because updates replace their contents.

For Claude Code, run `/plugin marketplace add scalevcom/skills` and then `/plugin install scalev-apps@scalev` to install the Apps plugin with the Scalev MCP connector. For the `skills` CLI, run `npx skills add scalevcom/skills`.

If you have `scalev-landing-pages`, upgrade the CLI first with `npm install -g @scalev/cli@latest`. Run `scalev skill update` in each app that uses it, or add `--global` for a home installation. The CLI recognizes both names, backs up the old directory outside the skills folder and reports its path. The active skill is `scalev-pages`.

Try a read-only task first.

> Use the Scalev Pages skill. Check the selected business, list the saved displays for this page and tell me which one is published. Leave the files and the live page unchanged.

With the remote MCP connector, use `list_skills` to discover names and `get_skill` to load instructions. The connector cannot upload files from your computer. Use the local CLI for that step.
