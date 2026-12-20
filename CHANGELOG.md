# Changes

## Unreleased
- `--min-risk nan` hid every finding, so the report looked as if nothing had changed.
- A `--since` file that was valid JSON but not an earlier `--json` result ended in a Python error.
- A catalog file holding a list, or without an `assets` list, ended in a Python error.
- `--json`, `--html`, `--csv` or `--write-baseline` into a folder that does not exist ended in a Python error.
- `--only ""` showed an empty report as if nothing had changed.
- A `"sensitivity": "high"` in the catalog gave a message that did not say which table or which field was wrong.
- A settings file with `"hop_decay": "half"` ended in a Python error.
- A baseline that listed a table's columns without their types ended in a Python error.
- A catalog with `"queries_30d": "lots"` ended in a Python error instead of saying what is wrong.
- A table that had no columns in the baseline crashed the run with a division by zero.
- The "scored zero" list no longer shows a stray double space when a change has a note after a colon.
- `--only act` or `--only "Act, Monitor"` showed an empty report with no warning. Bands are now read in any case and with spaces, and an unknown band is refused.
- `--top 0` showed every finding and `--top -1` quietly dropped the last one. Both are now refused.
- A `--since` file that was not valid JSON crashed with a Python error. It now says which file.
- `--write-baseline` with a catalog that was not valid JSON, or had an asset without a schema, crashed and could leave an empty baseline file. It now says what is wrong and writes nothing.

## 0.7.0
- Naming one tag in a config keeps the other default weights.
- Bad catalog values and a malformed safe-type list are named in the error.
- `--quiet` prints one summary line.
- The catalog and baseline are read once per run.

## 0.6.0
- `ignore` patterns in the config skip tables such as scratch copies.
- `--min-risk` hides quiet findings.
- An asset can state its own `sensitivity`.
- Findings mention consumers whose use is rising.
- The report totals risk by business domain.
- `docs/example.md` shows real output and is checked by a test.

## 0.5.0
- All files are read and written as UTF-8.
- Lineage is looked up once, not once per finding (3,000 tables in well under a second).
- `--explain` lists each downstream consumer; the JSON gains a `consumers` key (see `docs/json-output.md`).
- Ruff in CI; contributing notes.

## 0.4.0
- A widening type change (int to bigint) is scored as mild.
- A removal next to an addition is flagged as a possible rename.
- `--since` shows what is new, resolved or moved since an earlier `--json` run.
- `docs/scoring.md` explains the score in plain English.

## 0.3.1
- `--version` and `--top N`.
- Duplicate asset ids are rejected; lineage that mentions an unknown table warns.
- A filtered-out report says "Nothing to show."

## 0.3.0
- Consumers are weighed by business domain as well as tags.
- A change to a key column is worse than to an ordinary one.
- `--format github` for CI annotations; the report has a by-band summary line.
- `docs/format.md` describes the input and exit codes.
- Tests prove input order never changes the result.

## 0.2.0
- Options: `--fail-on`, `--only`, `--explain`, `--max-hops`, `--stability`, `--write-baseline`, `--html`, `--csv`.
- A missing owner now counts as missing evidence.
- A dropped table is scored, not just dropped columns.
- Each verdict says what would change it.
- Bad settings and missing files give a plain message.
- Lineage cycles no longer count a table as its own consumer.

## 0.1.0
- First version: hazard x dose x exposure x receptor x uncertainty, with a written reference case for the action line.
