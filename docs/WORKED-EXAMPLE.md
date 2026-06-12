# Worked Example — Real Outputs, Captured the Day the Hooks Were Written

Updated: 2026-06-12

Everything below is a real terminal capture from the live system this template
was extracted from (2026-06-12). Private terms are redacted as `<private-name>`
and automation names were genericized — nothing else was edited. This is the
proof that the enforcement layer is not theoretical.

## 1. The anonymization hook blocks a poisoned commit

This repository itself is maintained under a pseudonym. The pre-commit hook reads
a blocklist that lives *outside* the repo and refuses any commit containing a
blocklisted term. Test: stage a file deliberately containing two private terms,
then try to commit.

```console
$ echo "This file mentions <private-name> and <private-place> on purpose." > poison_test.md
$ git add poison_test.md
$ git commit -m "poison test"
COMMIT BLOCKED — blocklisted term '<private-name>' found in poison_test.md
COMMIT BLOCKED — blocklisted term '<private-place>' found in poison_test.md
$ echo $?
1
```

The commit never happened. No discipline involved — the hook cannot be forgotten,
only deliberately bypassed. (Lesson 1: prose rules are documentation; hooks are
guarantees.)

## 2. The heartbeat check catches two real silent deaths

The same morning this hook was written, it was pointed at three automations the
system *believed* were running:

```console
$ python hooks/heartbeat_check.py heartbeats.json
HEARTBEAT DEAD file-watcher         pid 11628 not running (stale pid file)
HEARTBEAT DEAD nightly-pipeline     task has NEVER run: NightlyPipelineTask
HEARTBEAT OK   pipeline-report      fresh (34.3 h)
$ echo $?
1
```

Two out of three were dead — and had been for some time:

- the file watcher's PID file was written **that very morning at 08:35**, but the
  process behind PID 11628 no longer existed;
- the nightly scheduled task had **never fired once** (the machine sleeps at
  2 AM — its precondition was structurally false). Windows marks a task that
  has never run with special placeholder values — exactly what the check looks
  for (the actual codes are documented in the script).

Both deaths were invisible in the memory files, which confidently described an
"operational" automated system. (Lesson 4: an automation without a verified
heartbeat is dead and lying about it.)

The fix that followed was not "restart everything": the scheduled task's
precondition being structurally false, it was *reclassified as opportunistic*
in the memory and removed from the alarm path — the manual run became the
documented nominal mode.

## 3. The loop closing: what the agent wrote back

Within the same session, the memory system absorbed the findings (paths and names
genericized):

- `STATE.md` — watcher moved to `IN PROGRESS`: *"restart watcher + fix
  inter-process lock"*; nightly task removed from the alarm queue
- decision log — new entry: *"nightly run OPTIONAL: manual is the nominal mode
  (machine off at night — an automation requiring 24/7 uptime that doesn't exist
  generates recurring false alarms)"*
- the project memory file and the auto-loaded index were updated in the same
  response — not "later" (the no-intent-without-action rule)

Next session, the agent reloads the index, reads the state file, and starts from
reality instead of from the system's flattering self-image. That is the whole
point.
