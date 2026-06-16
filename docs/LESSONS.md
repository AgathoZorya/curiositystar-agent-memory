# Five Hard-Won Lessons from Two Months of File-Based Agent Memory

Updated: 2026-06-12

Each lesson below cost us a real, documented bug or incident. Demos show the happy
path; this is the unhappy path, which is where the design actually gets decided.

## 1. A written rule is an instruction, not a barrier — only hooks block

We maintained a growing rulebook in the agent's instruction file (`CLAUDE.md`),
including an absolute rule born from a previous bug ("NEVER use API X, always Y").
Months later, that very rule — written as an absolute for one runtime version —
silently broke compatibility with an older runtime still in production. The model
followed the rule perfectly; the rule itself was wrong, and nothing mechanical
checked the real constraint.

**Fix that worked:** encode the *true* constraint (a version range, not one version),
then enforce it with a pre-write hook that blocks the forbidden patterns at edit
time. Rules in prose are documentation; rules in hooks are guarantees. After this
incident, every recurring bug pattern gets a regex in the hook *in the same response
that fixes the bug*.

## 2. An unsourced AI claim stored in memory becomes a toxic "fact"

A consulting AI (used as an architecture reviewer) confidently described the
quartile algorithm of a calculator model. We integrated it into memory. The next
day, another work session almost built an entire computation engine on top of it.
A last-minute check against the vendor's official knowledge base showed the claim
was a hallucination — the real algorithm was different, and the planned
"compensation layer" was unnecessary.

**Fix that worked:** memory entries that assert external facts must carry their
primary source. Before building on a stored claim, re-verify it at the source.
Corollary: the real work turned out to be 10× smaller than planned — verification
is not overhead, it is scoping.

## 3. History and actionable state are two different needs — two different files

We kept a rich append-only session log ("what happened, session by session") and a
detailed per-project memory. Despite all of it, the human owner opened a session one
morning genuinely lost: "what is actually waiting on me right now?" had no answer
anywhere — reconstructing it required cross-referencing four files.

**Fix that worked:** a single short `STATE.md` with explicit queues — WAITING ON
HUMAN / IN PROGRESS / TO LAUNCH / STABLE — updated as part of the same command that
updates the logs. The append-only history answers "why"; the state file answers
"what now". Merging them produces a file that answers neither.

**Field corroboration (thanks to @yurukusa, who hit the same five in the same
order):** an independent practitioner running the same setup split this *three*
ways rather than two — an event log (what happened), a state file (where I am),
and a separate "waiting on a human" file (what's actually blocked). Worth noting:
our `STATE.md` already carries WAITING ON HUMAN as its top queue, which is the
same idea — promoting "blocked on a human" to a first-class, unmissable place,
whether that's a dedicated file or the lead queue of the state file. The point is
that "what's blocked on someone else" must never be buried inside "what happened".

## 4. An automation without a verified heartbeat dies silently

A nightly scraping pipeline, a file watcher, a scheduled task: all three were
presumed running. A systematic audit found all three dead — the scheduled task had
*never* fired (the machine sleeps at night), the watcher's PID file pointed to a
process that no longer existed. The memory files confidently described an
"operational" automated system.

**Fix that worked:** every automation gets a heartbeat check that is part of the
regular status command (scheduled-task last-run result, PID liveness, freshness of
output files). And when an automation's precondition is structurally false (machine
off at 2 AM), reclassify it as opportunistic instead of generating recurring false
alarms — the *manual* path becomes the nominal one, explicitly.

## 5. Two files with the same name in two folders = guaranteed drift

The state file existed in three copies (root, logs/, an old triage folder) and the
journal in two — different formats from different eras, all plausible. Sessions
wrote to whichever copy they found first. The drift was only caught during a manual
audit triggered by the owner feeling lost.

**Fix that worked:** one canonical location per document, enforced by checking file
timestamps *inside* the file (a dated "updated" line at a fixed position), because
filesystem dates lie — our IDE touched 15 transcript files in one batch, making
4-day-old sessions look current. The canonical date is the one written in the
content, never the one on the disk.

---

## The meta-lesson

All five lessons share one shape: **the system believed something about itself that
was no longer true** (a rule, a fact, a file's role, a daemon's liveness, a file's
freshness). File-based memory for agents works — but only with mechanisms that
force belief and reality back into contact: hooks, primary sources, heartbeats,
canonical paths, in-content timestamps. The agent re-reading its memory every
session is what makes the whole thing self-correcting: bad memory produces visibly
bad work within a day, which is a feature no human wiki ever had.
