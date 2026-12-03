# reproduce: run order

`METHODOLOGY.md` section 4 says "latin-square ordering" but does not give the order, and that file is frozen. This file adds the explicit schedule as a follow-up. It changes no task, arm, metric or threshold. The square below is a proposal for reproductions, not a record of the original runs; if the maintainers used a different square, this table is adjusted and the structure stays.

## schedule

Rows are the three tasks from `METHODOLOGY.md` section 4 (1 = behavior-preserving bug fix, 2 = cross-cutting feature, 3 = legacy slice replacement). Columns are the position in which that task's three arms run. Letters are arms: A baseline, B Superpowers, C OpenSpec.

| task | 1st run | 2nd run | 3rd run |
|---|---|---|---|
| 1 | A | B | C |
| 2 | B | C | A |
| 3 | C | A | B |

All 9 (task, arm) pairs appear once, and each arm appears once in every row and once in every column. Run the three tasks in order 1, 2, 3 where "nth run" means the nth run of that task's own sequence; keep each arm in its own worktree from the same start commit, as section 3 requires.

## warm-up

Before the first scored run, do the one unscored warm-up task on arm B and on arm C (not A), so first-contact tooling friction is not charged to the frameworks. Its results are not entered in the table.

## one-task pilot

For a pilot on a single task (see [issue 1](https://github.com/tonydzi/harness-abc-bench/issues/1)), run its three arms in a randomized order and record the random seed and the resulting order in your report. Copying one row of the square is also acceptable, but then say so, because with one row the arm order is the same as the learning order and the comparison cannot separate the two.

## check

`python tools/check_square.py` parses the table above and exits 0 if every row and every column holds A, B and C exactly once.
