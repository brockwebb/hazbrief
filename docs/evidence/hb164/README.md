# HB-164: the test suite run in parallel

Measured in November 2026 on a computer with 10 processor cores. The per-test tables behind these figures are not
published, and neither are most of the tests named in them.

## What was measured

- **Serial:** 2670 s (44 min 30 s) for 6,753 tests. The slowest 1 percent of tests take 47.3 percent of the summed test
  time; the slowest 100 take 56.3 percent.
- **What makes them slow** (the 100 slowest): the first use of a module's cached replay of a committed brief (48 tests,
  612 s), computation (21, 347 s), brief rebuilds (10, 224 s), corpus or fixture reads (6, 122 s), headless Chrome
  captures (10, 119 s), and kill-and-resume checks (5, 80 s).

## Why `--dist loadfile`, and why six workers

1. Tests spread one at a time over 10 workers were slower than serial, because every worker repeated each module's brief
   replays.
2. `--dist loadfile` keeps a module on one worker, so each module cache fills once: 10 workers ran the suite in 635 s
   with the serial counts.
3. At 10 workers headless Chrome failed in three of four completed runs. A lock that runs one Chrome at a time
   (`tests/one_chrome.py`) did not stop it on its own. At six workers (`--maxprocesses 6`) three consecutive runs passed.

No test was deleted, deselected, skipped or marked flaky for this.
