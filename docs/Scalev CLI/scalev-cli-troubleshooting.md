---
title: "Troubleshoot the CLI"
excerpt: "Resolve missing commands, stale installations, sign-in and permission problems, and interrupted changes."
deprecated: false
hidden: false
metadata:
  robots: index
---
Start with the commands below. They show the version, command groups and session status. Keep the account information private.

```sh
scalev --version
scalev help
scalev auth status
```

## A command is missing

- **The shell cannot find `scalev`.** Check `node --version` and `npm --version`. Install with `npm install -g @scalev/cli@latest`, then open a new terminal. Try `npx @scalev/cli@latest help` to run without a global install.
- **A command works with npx but fails after a global update.** Run `which -a scalev` on macOS or Linux, or `where.exe scalev` on Windows. If several copies appear, check which Node.js installation or package manager your shell uses. Update the copy that runs first.
- **`scalev update` cannot verify an installation.** Run `scalev update --check` to check npm separately. Use the original package manager to update the global install. A package release-age policy can delay installation. For a project dependency, update it in the project.
- **The CLI suggests several commands.** Specify the group. Use `scalev apps list` for projects, `scalev pages list` for landing pages or `scalev skill list` for official agent skills. Use `scalev apps link` to link a folder.
- **The action or option is unknown.** Inspect the installed version's syntax with `scalev help apps deploy` or `scalev help pages push`. Put options after the action. For Pages, write `--page-size 10` with a space.

## Sign-in or permissions fail

| Symptom | What to check |
| --- | --- |
| The browser did not open | Run `scalev auth login --no-open`. Open the printed link on the same computer and leave the terminal running until approval finishes. |
| Login, switch or logout says an API key is active | Check whether `SCALEV_API_KEY` is set without printing its value. Unset it in this shell to use your saved login. |
| The business is missing or disabled | Run `scalev auth businesses`. Select an enabled business or repeat browser authorization and approve the intended business. |
| Pages access is missing after an Apps login | Run `scalev auth login` and review both Apps and Pages permissions. Updating the CLI leaves older grants unchanged. |
| An operation is forbidden | Check `scalev auth scopes` and your business role. For optional access, sign in with the relevant [permission flags](/docs/scalev-cli-auth#request-permissions). An API key needs its own scopes. |
| Email sending fails even though the account has an email | Request `scalev auth login --with-email` and verify the business has Apps enabled. If you supply a custom sender, check `scalev email domains list`. |
| The login works in a terminal but fails in CI | Check the runner's credential, business and profile directory. Use a scoped API key for unattended work. |

## The target looks wrong

Stop before writing. Run `scalev auth` and check for a command-specific `--profile` or `--business`. From a linked Apps folder, compare `scalev apps get` with the project ID, API and business in `scalev.json`. Use a different folder or explicitly relink the intended project.

For Pages, use numeric IDs for pages and displays. A published page's runtime uses its public unique ID, its page API key and the exact origin including the scheme. A business API key cannot replace those credentials.

## A change failed or timed out

| Situation | Safe next step |
| --- | --- |
| Preview deployment failed | Inspect `scalev apps deployments get DEPLOYMENT_ID` and `scalev apps deployments diagnostics DEPLOYMENT_ID`. Check which environment the operation targets before retrying. |
| Preview succeeded but publication failed | Check the deployment and current release first. When resuming the same operation, reuse the original idempotency key. |
| A page pull would overwrite a file | Choose a new filename for `--out` and compare both files. |
| Validation returned `valid: false` | Read the field errors and warnings. Fix the HTML or display settings and rerun validation. |
| The latest saved display changed | Run `scalev pages displays list PAGE_ID` and inspect the newer version. Reconcile the changes before updating `--if-latest`. |
| The result of a page push is unclear | Check display history for the new draft before repeating the write. |
| Email delivery is uncertain | Inspect `scalev email logs EMAIL_ID`. For `outcome_unknown`, wait for a provider update. A fresh idempotency key can cause a duplicate send. |

When reporting a problem, share the CLI version, command with placeholders, exit status and a redacted error. Remove credentials, sign-in URLs, private links, customer details, verification codes and tokens. Avoid sharing complete JSON responses or profile files.
