# u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012

Sliding 15-Puzzle Blitz: Fastest Solver — free entry ($0 fee).

[![make.fun](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![rank](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/mohamad824/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012-v3/rank.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)
[![reward](https://make.fun/badge/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012/mohamad824/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012-v3/reward.svg)](https://make.fun/bounty/u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-sliding-15-puzzle-blitz-fastest-solver-15911012)

## Description

Exact solver for solvable 4x4 sliding 15-puzzles. Reads 10-14 boards back to back
from the single `.in` file in `MAKEFUN_INPUT_DIR` (fallback `/input`) and writes
one minimum single-tile-slide count per board to a same-basename `.out` in
`MAKEFUN_OUTPUT_DIR` (fallback `/output`). Stdin/stdout is the fallback when no
input file exists.

Solver: IDA* with Manhattan distance plus linear conflicts, heuristic carried
incrementally, a per-iteration transposition table (board -> min g visited), and
successor ordering by heuristic delta. Pure Python 3.13 standard library, no
network, deterministic UTF-8 output.

## How to run

```bash
python3 main.py
```

Set `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` to use file mode. With no input
file present, boards are read from standard input and results written to
standard output.

Sample:

```bash
printf '2 3 7 4\n1 5 0 8\n9 6 10 12\n13 14 11 15\n' | python3 main.py
# 9
```
