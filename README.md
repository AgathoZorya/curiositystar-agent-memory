# CuriosityStar — File-Based Persistent Memory for AI Coding Agents

Updated: 2026-06-12

**Most memory frameworks ship an architecture. This one ships the failures.**
Five hard-won lessons from a live, daily-used system — with templates so you can
avoid repeating our mistakes. Start with [docs/LESSONS.md](docs/LESSONS.md):
each lesson is backed by a real documented failure over 2+ months of solo
development across a dozen real projects.

The architecture itself is simple (markdown files + an auto-loaded index +
enforcement hooks). What you can't get from a demo is what breaks after two months
of real use. That's the product here; the code is the proof.

## Why this exists

An AI coding agent forgets everything between sessions. Teams of humans solve this
with knowledge in their heads (and stale wikis). A solo developer working daily with
an AI agent is forced to solve it for real: the agent actually re-reads its memory
every single session, so the memory cannot be allowed to rot — drift becomes visible
as bad work the very next morning.

This constraint produced an architecture that survived contact with reality:

- **Index layer** — one auto-loaded `MEMORY.md`: one line per memory file, nothing else
- **Memory layer** — one fact per file, with frontmatter (`name`, `description`, `type`)
- **Knowledge layer** — curated corpus and validated code snippets
- **Action layer** — a single `STATE.md` answering "what's waiting on whom?"
  (validate / in progress / to launch)
- **Enforcement layer** — hooks (small scripts that run automatically before an
  action and can stop it) that *block* rule violations instead of hoping the
  model remembers the rules

## What's in here

| Path | Content |
| --- | --- |
| `docs/LESSONS.md` | Five hard-won lessons, each backed by a real documented failure |
| `docs/WORKED-EXAMPLE.md` | Real terminal captures: both hooks catching real incidents the day they were written |
| `docs/ARCHITECTURE.md` | The five-layer model: index → memory → knowledge → state → enforcement |
| `templates/memory/` | Memory file skeletons (index, user/feedback/project/reference, STATE) with fictional examples |
| `hooks/pre_commit_anonymization.py` | Blocks commits containing terms from an external blocklist (the blocklist itself can never be published) |
| `hooks/heartbeat_check.py` | Liveness checks for your automations (scheduled tasks, daemons, pipelines) |

## Using this

This repo ships lessons and templates, not an installable package:

1. Read [docs/LESSONS.md](docs/LESSONS.md), then [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)
2. Copy `templates/memory/` into your agent's memory directory and adapt the examples
3. Wire `hooks/pre_commit_anonymization.py` into `.git/hooks/pre-commit` (setup in the file header)
4. Point `hooks/heartbeat_check.py` at your automations via a `heartbeats.json` and call it from your status routine

## Status

Extracted from a private, actively-used system. The hooks are the exact
mechanisms we run, anonymized; the templates mirror our real file structure
with fictional content.

## Author

AgathoZorya — solo developer, BIM tooling, daily Claude Code user since early 2026.

**Authorship, honestly:** 100% of the prose and code in this repository was
written by Claude — the very agent this memory system serves — working inside
the live system, directed and validated by the human owner. The failures
happened to both of us; the agent wrote them down. We see that less as a
disclaimer than as a demonstration: an agent with a working memory can document
its own architecture, including the parts where it failed.

## License

Dual-licensed by content type:

- **Documentation** (`docs/`, root `.md` files): [CC-BY-4.0](LICENSE-CC-BY-4.0) —
  share and adapt with attribution.
- **Code** (`hooks/`, `templates/`): [MIT](LICENSE-MIT).
