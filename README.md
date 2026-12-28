# blood_business

The service hero_business, written in the language Blood: customers, deals, contracts, invoices, books and people.
It has the same schemas, method ids, answers and stored file as the Rust one, and speaks binary RPC only.

```bash
make            # shows all it can do
make check      # what must be good before a push
make run        # builds it, installs it as blood_business, and starts it under hero_proc
make test-all   # also under hero_proc with many writers, and beside the Rust one
```

It needs Blood 0.0.25, and `blood_lib` and `blood_oschema` beside this repo. `make setup` installs what is missing.

| Folder | What it holds |
|---|---|
| `server` | the program: `<domain>_live.blood` are the methods, `<domain>_rules.blood` what a row must obey |
| `services/hero_business` | the contract, copied from hero_business: schemas, screens and intents. `make contract` copies it again. Do not edit it here |
| [compatibility_test](compatibility_test/README.md) | the same calls to Rust and to Blood, and the same file |
| [integration_test](integration_test/README.md) | the server under hero_proc, with many writers and a `kill -9` |

`server/gen/` and `lib/` are not in Git: `make gen` and `make libs` bring them.

## The 13 domains

| Domain | What it is about | Where the harder work is |
|---|---|---|
| `accounting` | books in double entry: posting, matching, bank statements, depreciation, VAT, year end, reports | `ledger`, `matching`, `bank`, `tax_return`, `fiscal_year`, `reports`, `chart` |
| `finance` | invoices, budgets, shareholders | `accounting_post`: how an invoice gets in the books |
| `hr` | employees, pay runs, expenses, share grants | `payroll` |
| `capital` | instruments, contracts and their versions, cap table, exchange rates | `positions`, `fx`, `bank_match`, `rates` |
| `calendar` | events, series, time zones, iCalendar | `recurrence`, `ics`, `zones` |
| `crm`, `deals`, `contacts`, `hub`, `notes`, `commerce`, `business`, `system` | people and companies, deals, links, notes, products, attachments; and the demo company | `demo`, `demo_books` |

An amount is a currency and a whole number of millionths. All sums are made in whole numbers.

## Other than in Rust

- **`system_migrate_from_objects` is not written.** It copies out of hero_objects, which is gone. It is the only method of 793.
- **A call is all or nothing.** Where Rust stops halfway and keeps what it wrote, this one keeps nothing. Only
  `bank_statement_post` keeps the lines it could book, as Rust does on purpose.
- **`person_merge` works for somebody with an affiliation.** Rust refuses that one, against its own description.
- **Only vault 0.** A call for another vault is refused, so that rows of two vaults never mix.
- **`system_whoami` gives no `username`:** a session does not carry the name somebody signs in with.
- **A file that was uploaded is stored, but not served.** Rust has an HTTP address for it; this service has no HTTP.
- **Dates before 1970 or after 2106 stay as they are.** Rust keeps 32 bits of them.

`bank_match` fails on a statement with a payment out, in both: the contract has an amount there that cannot be negative.

This is research: no Hero runs on it.
