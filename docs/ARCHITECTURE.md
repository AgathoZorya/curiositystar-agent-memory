# Architecture — File-Based Persistent Memory for AI Agents

Updated: 2026-06-12

Five layers, from "loaded every session" down to "checked mechanically".
Every design choice below is downstream of a lesson in [LESSONS.md](LESSONS.md).

```text
┌─────────────────────────────────────────────────────────────┐
│ 1. INDEX        MEMORY.md — auto-loaded each session        │
│                 one line per memory file, nothing else      │
├─────────────────────────────────────────────────────────────┤
│ 2. MEMORY       one fact per file, frontmatter, [[links]]   │
│                 types: user / feedback / project / reference│
├─────────────────────────────────────────────────────────────┤
│ 3. KNOWLEDGE    curated corpus + validated code snippets    │
│                 pulled on demand, never auto-loaded         │
├─────────────────────────────────────────────────────────────┤
│ 4. STATE        STATE.md (action queues)  ≠  session log    │
│    & HISTORY    "what now?"               "what happened?"  │
├─────────────────────────────────────────────────────────────┤
│ 5. ENFORCEMENT  pre-write / pre-commit hooks, heartbeats    │
│                 rules that BLOCK, not rules that ask nicely │
└─────────────────────────────────────────────────────────────┘
```

## Layer 1 — The index (`MEMORY.md`)

The only file injected into the agent's context at session start. Strict format:
one line per memory file — `[title](file.md) — one-line hook` — and nothing else.

- **Never put memory content in the index.** The index is a table of contents;
  the moment it carries facts, it competes with the memory files and drifts.
- Size budget matters: every line costs context tokens every session. Prune
  aggressively; merge near-duplicates.
- The index can also carry a short **session-start protocol** (5–10 numbered
  checks: read overnight reports, check for new bugs, detect drift).

## Layer 2 — Memory files (one fact per file)

Each file holds one fact or one project state, with frontmatter:

```yaml
---
name: short-kebab-slug
description: one line — used to decide relevance in future sessions
type: user | feedback | project | reference
---
```

- `user` — who the human is (role, expertise, preferences)
- `feedback` — corrections and confirmed approaches, **always with the why**
- `project` — ongoing work and constraints not derivable from the code itself
- `reference` — curated external knowledge, with a `last_verified` date

Rules that survived contact with reality:

- **Update, don't duplicate.** Before writing, search for an existing file that
  covers the topic. Two files about one fact = guaranteed contradiction later.
- **Delete wrong memories.** A stale memory is worse than no memory (Lesson 2).
- **Source external facts.** Any claim about the outside world (an API, an
  algorithm, a tool's behavior) carries a primary source link, or it doesn't
  go in (Lesson 2).
- **Link liberally** with `[[name]]` — a link to a not-yet-written memory marks
  something worth writing, not an error.
- **In-content timestamp** — an `Updated: YYYY-MM-DD` line at a fixed position
  (first line after the H1), because filesystem dates lie (Lesson 5).

## Layer 3 — Knowledge corpus and snippets

Reference material too large for the memory layer: API notes, validated
production code snippets, domain rules. Indexed by a single `index.md` per
folder, pulled on demand. The memory layer points here; the agent reads it
only when the task needs it.

## Layer 4 — State vs history (two files, on purpose)

This is Lesson 3, and the highest-leverage fix we made:

- **`STATE.md`** — short, action-oriented, four queues:
  `WAITING ON HUMAN` / `IN PROGRESS` / `TO LAUNCH` / `STABLE`.
  One line per item: *what · where · concrete next action*.
  Answers the question the human actually asks: *"what now?"*
- **Session log** — append-only, one block per session: what was done, what
  was decided, what's next. Answers *"what happened and why?"*

Both are updated by the **same closing command** — if updating the state file
is a separate step, it will be skipped, and the state file will rot.

## Layer 5 — Enforcement (hooks and heartbeats)

Prose rules are documentation; hooks are guarantees (Lesson 1).

- **Pre-write hooks** — block file writes containing forbidden patterns
  (API misuse, known bug patterns). Every recurring bug gets a new pattern
  *in the same response that fixes the bug*.
- **Pre-commit hooks** — see [`hooks/pre_commit_anonymization.py`](../hooks/pre_commit_anonymization.py):
  blocks commits containing terms from an external blocklist (the blocklist
  itself lives outside the repo, so it can never be published by accident).
- **Heartbeats** — see [`hooks/heartbeat_check.py`](../hooks/heartbeat_check.py):
  every automation (scheduled task, watcher daemon, pipeline) gets a liveness
  check wired into the regular status command. An automation without a
  verified heartbeat is dead and lying about it (Lesson 4).

## The maintenance loop

Four short commands keep the system honest (names are conventions — adapt):

| Command | Role |
| --- | --- |
| `status` | system photo: heartbeats, drift, freshness |
| `audit` | memory coherence: lint, stale `last_verified`, contradictions |
| `log` | write the session block + update `STATE.md` (same command, always) |
| `sync` | propagate every cross-file dependency in one pass |

Plus one meta-rule that outranks the others: **no intent without action** —
"I'll note that later" is forbidden; enrichment happens in the same response
as the work, or it states explicitly why it can't.

## Why this stays alive when wikis die

The reader is not a human who believes they remember — it's an agent that
genuinely reloads the memory every session. Bad memory produces visibly bad
work within a day. That feedback loop is the maintenance mechanism no human
wiki ever had; everything above just keeps the loop tight.
