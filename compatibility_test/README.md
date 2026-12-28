# Compatibility test

The same calls to the real hero_business in Rust and to the one in Blood, and every answer compared: also what is
refused, with its code and words.

```bash
./run.sh                    # everything: about 5 minutes
./run.sh crm finance        # some domains
./compare.py --show notes   # also what Rust answered
```

A real `hero_business` may not run at the same time: the Rust server of this test, `judge/`, uses its name. It is the
real one, built from `../../hero_business`, with SQLite as its store. Both are called as JSON through hero_router.

| Part | Both start with | `steps/<domain>.py` |
|---|---|---|
| `compare.py` | an empty store | `steps(c)` |
| `compare.py --demo` | the demo company, in a file that Rust wrote | `demo(c)` |
| `compare.py --back` | the demo company, in a file that Blood wrote | `demo(c)` |

So each reads what the other wrote, with the next sid of each type. `demo_load` compares every row of every type.

- **A call with a wrong form counts as a mistake in the list:** both refuse it, so it would compare nothing.
- **The time of the run** is written as `NOW`, and the name of our service as that of the Rust one.
- **Every call is made as the box.** What a member may see and do is in the unit tests, `../server/*_tests.blood`.
- **`rate_fetch` asks the European Central Bank,** once from each side.

The files are in `~/hero/var/test_blood_business/`; that folder may be emptied when no test runs.

`./compare.py --corpus` makes `../server/corpus.bin` again: the rows of `hero_business/data`, as Rust stores them.
Do that when that data or the contract changes.
