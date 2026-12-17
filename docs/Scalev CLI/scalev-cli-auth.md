---
title: "Accounts, businesses and permissions"
excerpt: "Check who signed in, choose a business for one request or a whole profile, and grant optional CLI permissions."
deprecated: false
hidden: false
metadata:
  robots: index
---
A **profile** saves a login on this computer. A **business** determines which Scalev records you can access. A **project** is an app within a business. You can use the same account for several businesses and link different folders to different projects.

## Check your session

```sh
scalev auth
scalev auth businesses
scalev auth scopes
```

`scalev auth` is shorthand for `scalev auth status`. It shows the account name and email when available, how you signed in, the API address and the active business. `scalev auth whoami` shows the same identity for a signed-in session. You do not need email-sending permissions to view your own address.

`scalev auth businesses` lists businesses connected to the current session. The asterisk marks the active one. Only enabled businesses are available for switching. `scalev auth scopes` lists the permissions the API reports for the selected business.

## Choose a business

Use the unique business ID from `scalev auth businesses` wherever you see `BUSINESS_ID`. For a one-off read, pass it to the command.

```sh
scalev pages list --business BUSINESS_ID --page-size 5
scalev auth
```

The saved selection stays the same. To change the default for later commands, run `scalev auth switch` and choose a number. Enter `0` to cancel. You can also use one of the following forms.

| Target | Example |
| --- | --- |
| Unique business ID | `scalev auth switch BUSINESS_ID` |
| Username | `scalev auth switch @example-shop` |
| Unique business name | `scalev auth switch "Example Shop"` |

Use the ID when names match more than one business. If a business is missing, run `scalev auth login` again and select it on the approval page. Switching only works for businesses this session can already access.

**Check linked projects before deploying.** Switching the active business leaves the project and business in `scalev.json` unchanged. Commands that use a linked folder can still target that business. Check `scalev apps get` from the folder. To change the link deliberately, run `scalev apps link --project PROJECT_ID` or use a separate folder.

## Request permissions

Run `scalev auth login` for Apps and Pages, or use `scalev auth login --business BUSINESS_ID` to specify the business during sign-in. Browser approval is still required. If the browser does not open automatically, run `scalev auth login --no-open` and open the printed URL on the same computer.

A fresh `scalev apps setup` login requests Apps access. A fresh `scalev pages setup` login requests Pages access. If the approval screen previously showed only Apps, run `scalev auth login` and approve Pages for the business where you want to work.

Add only the options you need. Include all the optional permissions you still need when signing in again.

| Login option | Additional access | Example command |
| --- | --- | --- |
| `--with-email` | Send transactional mail, inspect delivery events and manage sender identities | `scalev email logs` |
| `--with-logs` | Read Apps environment logs and follow live requests | `scalev apps logs --env preview` |
| `--with-secrets` | Manage Apps secret names and values for Preview and Production | `scalev apps secrets list` |
| `--with-page-tracking` | Manage pixels, tag containers and Google Ads destinations | `scalev pages tracking gtm list` |

For example, to inspect app logs and email activity, request both options in one login and verify the grant.

```sh
scalev auth login --with-logs --with-email
scalev auth scopes
```

Your business role and the permissions you approve also apply. Signing in again cannot grant permissions the business has not given you.

## Keep two accounts separate

Use a named profile for each account. Check the account shown in the browser before approving a new login.

```sh
scalev auth login --profile work
scalev auth businesses --profile work
scalev auth switch BUSINESS_ID --profile work
scalev apps list --profile work
scalev auth login --profile personal
scalev auth --profile personal
```

Use `--profile NAME` for one command, or set `SCALEV_PROFILE` for a shell session. The flag takes priority. The default profile name is `production`. Profile names can contain letters, numbers, underscores and hyphens. The name `local` defaults to a local development server. Your profile name does not select an app's Preview or Production environment.

Profiles contain private credentials. The default directory is `~/.config/scalev`. Set `SCALEV_CONFIG_HOME` to choose a different private directory. Keep these files out of project folders, logs and shared archives.

## Use an API key or sign out

For unattended jobs, supply a restricted [API key](/docs/authentication-with-api-key) as `SCALEV_API_KEY`. The key takes priority over saved profiles and belongs to one business. A key can have no user email. Clear the variable before browser login, account switching or logout.

To revoke one saved session, select its profile explicitly. Other profiles and linked folders stay in place.

```sh
scalev auth logout --profile work
scalev auth status --profile work --json
```

After logout, the second command returns `signed_in: false` if the profile is absent and no API key is active. See [automation](/docs/scalev-cli-automation) for checking the session without printing account details.
