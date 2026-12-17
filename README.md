# Scalev developer documentation

This repository is the Git source for [dev.scalev.com](https://dev.scalev.com), published through ReadMe Bi-Directional Sync.

## Structure

- `docs/` contains English guide pages and navigation order files.
- `changelog/` contains the source for ReadMe's unversioned native Changelog posts.
- `reference/openapi.json` contains the Scalev API v3 OpenAPI source.
- `reference/Scalev API/` contains generated ReadMe endpoint pages.
- `reference/ReadMeConfig/` contains ReadMe's hidden API reference configuration pages.

## Validate changes

```sh
python3 scripts/sync_openapi_reference.py --check
python3 scripts/sync_cli_reference.py --check
python3 scripts/validate_docs.py
```

After updating the OpenAPI file, run `python3 scripts/sync_openapi_reference.py` to regenerate the endpoint pages. Push documentation changes to the ReadMe-connected `v3` branch to publish them.

Guide and API reference content publish through ReadMe Bi-Directional Sync. Changelog posts publish through `.github/workflows/publish-changelog.yml` using the `README_API_KEY` repository secret because ReadMe changelogs are shared across versions and are not part of the versioned Git sync tree.

## ReadMe project settings

The following site-wide settings are managed in the ReadMe dashboard and are not part of Bi-Directional Sync:

- In **Appearance → Navigation**, leave page icons off, show Discussions, and add Status after Changelog as a **Link URL** to `https://status.scalev.com`.
- In **Appearance → Changelog**, use the **Continuous** layout so each repo-managed post displays its opening summary.

## CLI command reference

Scalev CLI has a dedicated category in `docs/Scalev CLI/`. Edit guide prose and navigation directly. Generate the syntax tables in `scalev-cli-commands.md` and the HTTP request tables in `scalev-cli-reference.md` from the same CLI build. The generator keeps the surrounding guide text.

```sh
scalev help --all --json | python3 scripts/sync_cli_reference.py --catalog -
scalev help --all --json | python3 scripts/sync_cli_reference.py --catalog - --check
```

You can also pass a JSON file from a candidate build to `--catalog`. The full check compares command usage, command summaries and mappings, and verifies operation IDs, API summaries and descriptions against `reference/openapi.json`. If API text differs, sync the corresponding public OpenAPI source before regenerating. The docs-only CI check validates API links, methods, paths, summaries and Apps and Pages route coverage without installing a CLI. Run the full catalog check for changes to CLI commands or their options.
