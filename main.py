#!/usr/bin/env python3
"""Sliding 15-Puzzle Blitz: exact fastest solver.

Pure Python 3.13 stdlib. IDA* with Manhattan distance + linear conflicts
(heuristic carried incrementally), per-iteration transposition table, and
successor ordering by heuristic delta. Board state is a 64-bit int of 4-bit
nibbles (square i at bits 4*i..4*i+3) for fast hashing and successor
generation.

Reads boards from the single .in file in MAKEFUN_INPUT_DIR (fallback /input),
writes one minimum-move integer per board to a same-basename .out in
MAKEFUN_OUTPUT_DIR (fallback /output). Stdin/stdout is used only when no
input file exists.
"""

import os
import sys

sys.setrecursionlimit(100000)

GOAL = (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 0)

# Board convention: square i holds tile (b >> (4*i)) & 15 (square 0 = LSB).
GOAL_INT = 0
for i, t in enumerate(GOAL):
    GOAL_INT |= t << (4 * i)

# Manhattan distance from every board square to every tile's goal square.
MANH = [[0] * 16 for _ in range(16)]
for pos in range(16):
    pr, pc = divmod(pos, 4)
    for tile in range(16):
        gr, gc = divmod(tile - 1, 4) if tile else (3, 3)
        MANH[pos][tile] = abs(pr - gr) + abs(pc - gc)

# Blank neighbors per square.
NEIGHBORS = [[] for _ in range(16)]
for pos in range(16):
    r, c = divmod(pos, 4)
    for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        nr, nc = r + dr, c + dc
        if 0 <= nr < 4 and 0 <= nc < 4:
            NEIGHBORS[pos].append(nr * 4 + nc)

ROW = [pos // 4 for pos in range(16)]
COL = [pos % 4 for pos in range(16)]

GOAL_ROW = [0] * 16
GOAL_COL = [0] * 16
for tile in range(1, 16):
    GOAL_ROW[tile] = (tile - 1) // 4
    GOAL_COL[tile] = (tile - 1) % 4
GOAL_ROW[0] = 3
GOAL_COL[0] = 3

CLR = [~(15 << (4 * p)) for p in range(16)]


def mhlc(b):
    """Manhattan distance + linear conflicts (full recompute, root node)."""
    manh = MANH
    gow = GOAL_ROW
    goc = GOAL_COL
    h = 0
    for i in range(16):
        t = (b >> (4 * i)) & 15
        if t:
            h += manh[i][t]
    for r in range(4):
        base = 4 * r
        seq = []
        for i in range(4):
            t = (b >> (4 * (base + i))) & 15
            if t and gow[t] == r:
                seq.append(goc[t])
        n = len(seq)
        for i in range(n):
            si = seq[i]
            for j in range(i + 1, n):
                if si > seq[j]:
                    h += 2
    for c in range(4):
        seq = []
        for r in range(4):
            t = (b >> (4 * (c + 4 * r))) & 15
            if t and goc[t] == c:
                seq.append(gow[t])
        n = len(seq)
        for i in range(n):
            si = seq[i]
            for j in range(i + 1, n):
                if si > seq[j]:
                    h += 2
    return h


def tile_row_conflicts(b, r, tile, pos_t):
    """Conflicts involving `tile` at position pos_t within row r."""
    if GOAL_ROW[tile] != r:
        return 0
    base = 4 * r
    gc_t = GOAL_COL[tile]
    total = 0
    shift_t = 4 * pos_t
    for i in range(4):
        p = base + i
        if p == pos_t:
            continue
        u = (b >> (4 * p)) & 15
        if u and GOAL_ROW[u] == r:
            if p > pos_t:
                if gc_t > GOAL_COL[u]:
                    total += 2
            elif gc_t < GOAL_COL[u]:
                total += 2
    return total


def tile_col_conflicts(b, c, tile, pos_t):
    """Conflicts involving `tile` at position pos_t within column c."""
    if GOAL_COL[tile] != c:
        return 0
    gc_t = GOAL_ROW[tile]
    total = 0
    shift_t = 4 * pos_t
    for r in range(4):
        p = c + 4 * r
        if p == pos_t:
            continue
        u = (b >> (4 * p)) & 15
        if u and GOAL_COL[u] == c:
            if r > ROW[pos_t]:
                if gc_t > GOAL_ROW[u]:
                    total += 2
            elif gc_t < GOAL_ROW[u]:
                total += 2
    return total


INF = None
FOUND = -1


def solve(b0, blank0):
    if b0 == GOAL_INT:
        return 0
    h = mhlc(b0)
    bound = h
    while True:
        tt = {}
        t = _search(b0, blank0, 0, bound, tt, -1, h)
        if t == FOUND:
            return bound
        if t is INF:
            return None
        bound = t


def _search(b, blank, g, bound, tt, prev_blank, h):
    manh = MANH
    neigh = NEIGHBORS
    clr = CLR
    goal = GOAL_INT
    trc = tile_row_conflicts
    tcc = tile_col_conflicts
    f = g + h
    if f > bound:
        return f
    if b == goal:
        return FOUND
    prev_g = tt.get(b)
    if prev_g is not None and prev_g <= g:
        return INF
    tt[b] = g
    g1 = g + 1
    succs = []
    for n in neigh[blank]:
        if n == prev_blank:
            continue
        tile = (b >> (4 * n)) & 15
        dman = manh[blank][tile] - manh[n][tile]
        dlc = -trc(b, ROW[n], tile, n)
        dlc -= tcc(b, COL[n], tile, n)
        nb = (b & clr[n] & clr[blank]) | (tile << (4 * blank))
        dlc += trc(nb, ROW[blank], tile, blank)
        dlc += tcc(nb, COL[blank], tile, blank)
        succs.append((h + dman + dlc, n, nb))
    succs.sort(key=lambda x: x[0])
    next_bound = INF
    for h1, n, nb in succs:
        r = _search(nb, n, g1, bound, tt, blank, h1)
        if r == FOUND:
            return FOUND
        if r is not INF and (next_bound is INF or r < next_bound):
            next_bound = r
    return next_bound


def read_input():
    inp_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    names = []
    try:
        names = [n for n in os.listdir(inp_dir) if n.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open(os.path.join(inp_dir, name), "r", encoding="utf-8") as f:
            data = f.read()
        return data, name[:-3], True
    data = sys.stdin.read()
    return data, None, False


def parse_boards(data):
    nums = [int(x) for x in data.split()]
    boards = []
    for i in range(0, len(nums) - len(nums) % 16, 16):
        chunk = nums[i:i + 16]
        b = 0
        blank = 0
        for k, t in enumerate(chunk):
            b |= t << (4 * k)
            if t == 0:
                blank = k
        boards.append((b, blank))
    return boards


def main():
    data, base, file_mode = read_input()
    boards = parse_boards(data)
    results = [str(solve(b, blank)) for b, blank in boards]
    if file_mode:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        try:
            os.makedirs(out_dir, exist_ok=True)
        except OSError:
            pass
        with open(os.path.join(out_dir, base + ".out"), "w", encoding="utf-8") as f:
            f.write("\n".join(results))
            if results:
                f.write("\n")
    else:
        out = sys.stdout
        for r in results:
            out.write(r + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
