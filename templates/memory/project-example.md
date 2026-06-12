---
name: project-orbit-tracker
description: orbit-tracker — hobby satellite pass predictor, v0.3 delivered, awaiting antenna field test
type: project
---

# orbit-tracker — satellite pass predictor

Updated: 2026-06-12

## What

CLI tool predicting satellite passes for a fixed ground antenna.
Stack: Python 3.12, Skyfield, SQLite cache. Repo: `~/projects/orbit-tracker`.

## State

v0.3 delivered 2026-06-10: pass prediction ±2 s vs reference implementation,
TLE auto-refresh with 48 h staleness guard.

## Constraints not derivable from the code

- The antenna rotor ignores elevation commands below 5° — predictions must
  filter those passes out, silently dropping them confused the user once already
- TLE source: official CelesTrak endpoints only (supply-chain rule)

## Next

1. Field test with the real antenna (waiting on the human — weather)
2. Then: Doppler correction table for the radio
