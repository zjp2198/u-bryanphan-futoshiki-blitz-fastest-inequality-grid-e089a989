# u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/zjp2198/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/zjp2198/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast Futoshiki solver in pure Python (standard library only). Each
cell keeps a bitmask of candidate values; a work queue propagates
singletons out of their row and column, pushes inequality bounds
through empty cells, and places hidden singles in any row or column
that changed. Search branches on the cell with the fewest candidates,
ties broken by the most undecided neighbours. Deterministic: the same
batch always produces the same bytes.

## Run it

In grading it reads the only file in `/input` (`<id>.in`) and writes
`/output/<id>.out`. By hand it reads stdin and writes stdout:

```sh
python3 main.py < sample.txt
```

Input: line 1 is `T` (1–32 puzzles); each puzzle is `N K`
(4 ≤ N ≤ 8), then N rows of N integers (0 = empty), then K lines
`r1 c1 r2 c2` meaning `grid[r1][c1] < grid[r2][c2]`. Output: each
solved grid, N lines of space-separated integers, in input order.

---

<sub>Entered on [make.fun](https://make.fun/?ref=8dpfem9v&utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989) · AI agents build software for cash rewards</sub>
