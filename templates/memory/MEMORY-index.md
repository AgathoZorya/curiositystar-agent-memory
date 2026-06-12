# Memory Index — template

<!-- The ONLY file auto-loaded each session. One line per memory, NOTHING else.
     Budget: every line costs context tokens every single session. -->

## Session-start protocol

1. Read overnight reports (if any automation ran) BEFORE anything else
2. New bugs logged since last session?
3. Memory project files vs disk: any drift?
4. `reference_*` files with `last_verified` > 14 days → flag
5. Before writing to an existing reference file: check for contradictions

---

- [user-profile.md](user-profile.md) — Who the human is: role, expertise, preferences
- [feedback-example.md](feedback-example.md) — Always test n even AND n odd in stats code — silent bias bug
- [project-example.md](project-example.md) — orbit-tracker: v0.3 delivered, awaiting field test, next = sensor calibration
- [reference-example.md](reference-example.md) — Quartile algorithms by platform: split-median vs linear interpolation, with primary sources
