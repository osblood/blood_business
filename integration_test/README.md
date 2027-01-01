# Integration test

`target/hbiz` as a real service: hero_proc runs it, and every call goes through hero_router.

```bash
make build              # in the root of the repo
integration_test/run.sh # about 20 seconds
```

| | Step | What must be true |
|---|---|---|
| 1 | hero_proc starts the server | it answers |
| 2 | the demo company is made | 114 entries are booked, and the trial balance is zero |
| 3 | 16 writers write 1600 notes, then send, book and pay 160 invoices, all at once | no sid twice; the entries of each journal are numbered without a gap; the balance is zero |
| 4 | `kill -9` while they write | hero_proc starts it again, every answered row is there, the balance is zero |
| 5 | the index is made again, the server is stopped | its socket is gone, and the SQLite of C finds the file whole |

It runs as `test_hero_business_blood`, with its data in `~/hero/var/test_hero_business_blood/`. Both are taken away
at the end, also after a mistake. It waits for a comparison that runs, for that uses the same name.

It does not show what happens when a machine loses its power: then the last second may be lost, as with Rust.

## The happ

```bash
integration_test/happ_test.py            # about two minutes; or only some kinds: happ_test.py company deal
```

Makes a `test_` record of each kind with every field filled, opens its form in the happ of this checkout (`hnav --app`, not
on the screen), saves it without a change, and it must be what it was. It uses the real service of this Hero and removes what it made.

Then it does what people do: makes a product from its page (`new`) and a customer (`customer`), types amounts that can and can not be read while somebody else changes the same record (`money`), adds a line to a quote (`lines`),
puts accounts on the lines of a bank statement and adds lines from `movements.csv` (`statement`), reads the files of other banks, and is asked which column is the amount where that can not be told (`columns`), types on while an answer is on its way (`late`), decides a request for leave that was changed elsewhere (`leave`), fills in amounts without cents (`yen`), changes a field that somebody else changed too, saves what is refused, and finds a booked line that stays (`both`), looks at what a new record starts with (`begun`), makes a company from inside a field (`inside`), finds and links records with Cmd+K and Cmd+L (`link`), goes away from a form that is not saved (`guard`), closes a deal as won (`won`), takes a link away (`unlink`),
keeps a file on a contract and on a company (`upload`), and in the calendar (`days`) leaves out one time of an event, drags another, one of them twice in a row, reads the hours by the clock of this machine,
pulls an event longer, writes the calendar to a file and reads it back. `employee` and `pay` only run when they are named:
a new employee leaves a line in the history of pay, which no method takes away.
