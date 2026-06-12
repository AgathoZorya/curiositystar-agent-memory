---
name: quartile-algorithms-by-platform
description: Quartile algorithms differ by platform — split-median vs linear interpolation, primary sources, divergence cases
type: reference
last_verified: 2026-06-12
---

# Quartile algorithms by platform

Updated: 2026-06-12

<!-- A reference memory asserts facts about the OUTSIDE world, so every claim
     carries a primary source. An unsourced claim integrated into memory
     becomes a toxic "fact" (LESSONS.md #2). -->

| Platform | Method | Primary source |
| --- | --- | --- |
| numpy `percentile` (default) | Linear interpolation (R-7) | numpy.org official docs |
| Python `statistics.quantiles(method='exclusive')` | Linear interpolation (R-6) | docs.python.org |
| Handheld calculators (several major brands) | Split-median (Moore & McCabe) | vendor knowledge base — link the exact article |

## Divergence behavior

- Methods agree on some n (coincidence of positions), diverge on others —
  never validate one method against another with a single dataset size.
  See [[stats-test-even-and-odd]].

## Verification rule

`last_verified` in the frontmatter is refreshed every time the sources are
re-checked. Anything older than 14 days gets flagged by the audit command.
