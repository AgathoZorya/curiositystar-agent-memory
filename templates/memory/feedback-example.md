---
name: stats-test-even-and-odd
description: Always test n even AND n odd in any statistics code — silent bias bug found in production
type: feedback
---

# Always test n even AND n odd in statistics code

Updated: 2026-06-12

A quartile function passed all tests with a 7-element dataset, then returned
wrong values for every even-sized dataset in production. The test data size
happened to coincide with the only case where two different algorithms agree.

**Why:** different quartile methods (split-median vs linear interpolation)
agree on some dataset sizes and diverge on others — a single test size can
mask a wrong algorithm entirely. See [[reference-example]].

**How to apply:** every test suite touching order statistics gets at minimum
n=4, n=5, n=6, n=7 cases. Never validate a statistical method against a
single dataset.
