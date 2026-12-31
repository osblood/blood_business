# CLI & Service Operations

Blood Business ships two standalone binaries installed in `~/hero/bin`: **`hbiz`** (the server daemon and lifecycle CLI) and **`hbiz_ui`** (the native desktop window).

## `hbiz` Service CLI Reference

All standard Hero daemon lifecycle commands are built directly into `hbiz`. Pass `--json` to `--status`, `--list`, `--health`, `--version`, or `--info` for machine-readable output.

<!-- mdbooklet:avoid-break-start -->
| Command | Description |
|---|---|
| `hbiz --start` | Start `blood_business` under `hero_proc` (falls back to `screen` if `hero_proc` is unavailable). Add `--screen` to force `screen`. |
| `hbiz --stop` | Gracefully stop the running `blood_business` service. |
| `hbiz --restart` | Stop and restart `blood_business` under `hero_proc`. |
| `hbiz --status [--json]` | Check whether the service is running (exit code `0` = running, `3` = stopped). |
| `hbiz --health [--json]` | Query live service health over `rpc_bin.sock`. |
| `hbiz --logs [-n 200] [-f]` | Show the last `N` log lines or follow live logs (`-f`). |
| `hbiz --server` | Run the server in the foreground against the default Hero database and Foundry store. |
| `hbiz --server NAME FILE [REPO]` | Run an isolated instance under custom service name `NAME` and SQLite path `FILE`. Rows sync to Foundry only when `REPO` is specified. |
| `hbiz --register` | Register the service definition with `hero_proc` without starting it. |
| `hbiz --delete` | Stop and unregister the service from `hero_proc` (preserves database and binary). |
| `hbiz --list [--json]` | List all running instances of `hbiz`. |
| `hbiz --info [--json]` | Display service name, version, and embedded Git commit stamp. |
| `hbiz --meta` | Print the embedded schemas, `happs`, `happs2`, and flows manifest as JSON. |
| `hbiz --version [--json]` | Print binary version metadata. |
<!-- mdbooklet:avoid-break-end -->

## Running an Isolated Sandbox Instance

To test workflows, import experimental accounting books, or train new staff without touching production Hero data, launch a named sandbox instance:

```bash
# Terminal 1: start an isolated server with its own SQLite file
hbiz --server test_sandbox /tmp/biz_sandbox.sqlite

# Terminal 2: seed the Acme Robotics demo company and open the UI against it
BUSINESS_SERVICE=test_sandbox hbiz_ui --load
BUSINESS_SERVICE=test_sandbox hbiz_ui
```

When finished, stop the foreground server (`Ctrl+C`) and remove `/tmp/biz_sandbox.sqlite`. Your primary `blood_business` database and Foundry repository remain completely untouched.

## `hbiz_ui` Environment Variables & Flags

Configure how the desktop window connects, polls, or runs automated checks:

| Variable / Flag | Default | Purpose |
|---|---|---|
| `BUSINESS_SERVICE` | `blood_business` | Target Hero business service name (socket `~/hero/var/sockets/local/<name>/rpc_bin.sock`). |
| `PLANNER_SERVICE` | `hero_planner` | Target Hero planner service used by the **Work** tab for projects and tasks. |
| `BUSINESS_POLL` | `30` | Background refresh interval in seconds (`0` disables periodic polling). |
| `hbiz_ui --load` | — | Calls `system_demo_load` to populate the Acme Robotics demo company (only succeeds on an empty database). |
| `hbiz_ui --check` | — | Runs a round-trip form integrity check across every stored record type against the target service. |
| `hbiz_ui --list-scenes` | — | Lists built-in deterministic headless QA scenes (`overview_empty`, `overview_loading`, `overview_populated`, `overview_error`, `sales_board`, `companies_list`, `palette`). |

## Repository Make Targets

Inside `/Users/despiegk/hero/code/blood_business`, the standard `Makefile` and `repo.mk` automate building, testing, installing, and documentation generation:

```bash
make help              # List all available targets and options
make check             # Regenerate schemas, verify gen/lib consistency, lint, unit tests, blood check
make install           # Build release hbiz + hbiz_ui and install both into ~/hero/bin
make run               # Build, install, and restart blood_business under hero_proc
make ui-run            # Build target/hbiz_ui and launch the desktop window
make ui-test           # Run offscreen end-to-end UI workflow and 3-size layout overlap tests
make ui-qa             # Capture light/dark QA snapshots across all deterministic scenes
make test-integration  # Multi-writer and crash-recovery integration test under hero_proc
make test-compat       # Side-by-side RPC and database parity test against Rust hero_business
make docs-check        # Verify manual chapter ordering and naming
make docs-build        # Build PDF and ebook manual with strict link/image validation
```

## Using *Every Command* for Advanced Operations

Every method declared in the 13 `.oschema` domains is accessible directly from the UI without writing scripts:

1. Click **Every command** near the bottom of the `hbiz_ui` sidebar.
2. Type keywords (for example, `depreciate`, `ics`, `foundry`, `tax_return`, or `rate_fetch`) to filter the 797 methods by domain, name, or schema description.
3. Click any command to open its dynamically generated parameter form, fill in arguments, and execute it. Read-only queries display structured tables or JSON results immediately; write methods refresh the affected views automatically.

<!-- mdbooklet:page-break -->

## Troubleshooting

| Symptom | Likely Cause | Resolution |
|---|---|---|
| `blood_business does not answer` banner in `hbiz_ui` | The `hbiz` daemon is stopped or not registered. | Run `hbiz --status`; if stopped, run `hbiz --start` (or `make run`) and click reload. |
| **Work** tab shows *The planner cannot be used now* | `hero_planner` is not running on this Hero. | Start `hplanner --start` or set `PLANNER_SERVICE` to your active planner instance. |
| `hbiz_ui --load` prints *the example company cannot be loaded* | The target database already contains records. | Demo loading only runs on an empty database to protect existing data. Use an isolated `--server test_...` instance for fresh demos. |
| `bank_match` rejects a bank statement with outgoing payments | Upstream schema contract forbids negative amounts on that call. | Use manual matching (`reconciliation_make`) or post lines via `bank_statement_post`. |
| Changes not visible in another window immediately | Polling interval has not elapsed yet (`BUSINESS_POLL`, default 30s). | Trigger a manual refresh or lower `BUSINESS_POLL`. |

<!-- mdbooklet:page-break -->
