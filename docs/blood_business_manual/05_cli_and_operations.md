# CLI & Service Operations

Blood Business is one program in `~/hero/bin`: **`hbiz`**, the server and its command line. Its screens are shown by Hero Navigator (`hnav`).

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

A second server with its own name and its own SQLite file leaves the real one alone. It is for programs that call it by that name; the screens always use `blood_business`.

```bash
hbiz --server test_sandbox FILE
```

Stop it with `Ctrl+C`, and delete its file.

## Repository Make Targets

Inside `~/hero/code/blood_business`, the standard `Makefile` and `repo.mk` automate building, testing, installing, and documentation generation:

```bash
make help              # List all available targets and options
make check             # Regenerate schemas, verify gen/lib consistency, lint, unit tests, blood check
make install           # Build release hbiz and install it into ~/hero/bin
make run               # Build, install, and restart blood_business under hero_proc
make happ              # Open the screens of this checkout in hnav
make happ-check        # Read every screen and say what is wrong with it
make happ-test         # Every form and what people do with it, off the screen, on the running service
make test-integration  # Multi-writer and crash-recovery integration test under hero_proc
make test-compat       # Side-by-side RPC and database parity test against Rust hero_business
make docs-check        # Verify manual chapter ordering and naming
make docs-build        # Build PDF and ebook manual with strict link/image validation
```

## Using *Commands* for Advanced Operations

Every method declared in the 13 `.oschema` domains can be used from the screens without writing scripts: what keeps records under **All records**, all else under **Commands**:

1. Open **Commands**, near the bottom of the sidebar.
2. Type a word (for example, `depreciate`, `ics`, `tax_return`, or `rate_fetch`) to find a method by its name or what it does.
3. Choose it, fill in its form, and press **Show** or **Do it**. The answer stands below, and can be saved.

<!-- mdbooklet:page-break -->

## Troubleshooting

| Symptom | Likely Cause | Resolution |
|---|---|---|
| A page says *there is no service blood_business* | The `hbiz` daemon is stopped or not registered. | Run `hbiz --status`; if stopped, run `hbiz --start` (or `make run`) and press **Try again**. |
| **Work** shows *The planner does not answer* | `hero_planner` is not running on this Hero. | Start it with `hplanner --start`. All else works without it. |
| **Load the example company** is refused | There are records already. | The example only goes into an empty business, so that it never mixes with yours. |
| `bank_match` rejects a bank statement with outgoing payments | Upstream schema contract forbids negative amounts on that call. | Use manual matching (`reconciliation_make`) or post lines via `bank_statement_post`. |
| A change of somebody else does not show at once | The pages look again every 30 seconds. | Wait, or open the page again. |

<!-- mdbooklet:page-break -->
