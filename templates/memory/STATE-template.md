# STATE — single action-oriented view

Updated: 2026-06-12

<!-- THE file that answers "what now?". Short, queues only.
     History lives in the append-only session log, NOT here (LESSONS.md #3).
     Updated by the same closing command that writes the session log —
     a separate step would be skipped, and this file would rot. -->

Maintenance rules:

- One line per item: **what · where · concrete next action**
- Delivered + validated → move to STABLE (or delete if trivial)
- Full project detail → its project memory file; history → session log

## 🔴 WAITING ON HUMAN (the bottleneck)

| What | Where | Concrete action |
| --- | --- | --- |
| orbit-tracker v0.3 | `~/projects/orbit-tracker` | Field test with the real antenna (weather permitting) |

## 🟡 IN PROGRESS

| What | State | Next action |
| --- | --- | --- |
| Doppler correction table | Design done | Implement lookup + unit tests |

## ⚪ TO LAUNCH (designed, never started)

| What | Design | First step |
| --- | --- | --- |
| Antenna rotor simulator | Sketch in project memory | Pick the serial mock library |

## ✅ STABLE (quick reference)

- TLE auto-refresh with staleness guard — in production since v0.3
