"""Futoshiki Blitz solver.

Reads a batch of Futoshiki puzzles (T, then per puzzle "N K", the grid
with 0 for empty, then K inequality lines "r1 c1 r2 c2" meaning the
first cell is smaller) and writes each solved grid.

Method: every cell keeps a bitmask of candidate values.  A work queue
drives propagation to a fixed point:

* a cell reduced to one value removes that value from its row and
  column;
* each inequality trims the smaller cell below the larger cell's
  largest remaining value and the larger cell above the smaller
  cell's smallest, so bounds travel through empty cells;
* in any row or column that changed, a value with only one cell left
  to hold it (a hidden single) is placed there.

Search then branches on an undecided cell with the fewest candidates
(ties broken by the most undecided neighbours), trying values
smallest first and copying the masks for each guess.  On the public
practice file and on locally generated minimal-clue puzzles this
hidden-single step cuts the search tree several-fold versus queue
propagation alone.  Deterministic: same input, same output bytes.
"""

import os
import sys

# POPCOUNT[m] = number of bits in m, for masks up to 8 values.
POPCOUNT = [bin(m).count("1") for m in range(256)]
# BIT_VALUE[1 << (v - 1)] = v
BIT_VALUE = {1 << (v - 1): v for v in range(1, 9)}
# Per-size structure cache: (peers, units, row unit of cell, column
# unit of cell).  A batch repeats sizes, so build each once.
_STRUCTURES = {}


def _structures(n):
    got = _STRUCTURES.get(n)
    if got is None:
        peers = []
        units = []
        row_of = []
        col_of = []
        for r in range(n):
            units.append(tuple(r * n + c for c in range(n)))
            units.append(tuple(c * n + r for c in range(n)))
        for r in range(n):
            for c in range(n):
                peers.append(tuple(
                    [r * n + cc for cc in range(n) if cc != c] +
                    [rr * n + c for rr in range(n) if rr != r]))
                row_of.append(2 * r)
                col_of.append(2 * c + 1)
        got = (peers, units, row_of, col_of)
        _STRUCTURES[n] = got
    return got


def solve(n, grid, ineqs):
    """Return the solved grid as a flat list of n*n values."""
    cells = n * n
    full = (1 << n) - 1
    peers, units, row_of, col_of = _structures(n)
    smaller = [[] for _ in range(cells)]  # cells that must exceed this one
    larger = [[] for _ in range(cells)]   # cells that must be below this one
    for a, b in ineqs:  # value[a] < value[b]
        smaller[a].append(b)
        larger[b].append(a)
    # above[v] = mask of values > v; below[v] = mask of values < v.
    above = [full & ~((1 << v) - 1) for v in range(n + 1)]
    below = [0] + [(1 << (v - 1)) - 1 for v in range(1, n + 1)]

    def propagate(dom, queue, dirty):
        """Shrink domains in place; False on contradiction.

        queue holds cells whose domain just shrank; dirty holds the
        row/column units worth rescanning for hidden singles.
        """
        inqueue = bytearray(cells)
        for i in queue:
            inqueue[i] = 1
        while True:
            while queue:
                i = queue.pop()
                inqueue[i] = 0
                d = dom[i]
                if d == 0:
                    return False
                if d & (d - 1) == 0:  # single value: leave row/column
                    for p in peers[i]:
                        if dom[p] & d:
                            nd = dom[p] & ~d
                            if nd == 0:
                                return False
                            dom[p] = nd
                            dirty.add(row_of[p])
                            dirty.add(col_of[p])
                            if not inqueue[p]:
                                inqueue[p] = 1
                                queue.append(p)
                # Inequality bounds from this cell's extremes.
                lo = (d & -d).bit_length()   # smallest candidate
                hi = d.bit_length()          # largest candidate
                keep_above = above[lo]       # partners must exceed lo
                for b in smaller[i]:
                    if dom[b] & ~keep_above:
                        nd = dom[b] & keep_above
                        if nd == 0:
                            return False
                        dom[b] = nd
                        dirty.add(row_of[b])
                        dirty.add(col_of[b])
                        if not inqueue[b]:
                            inqueue[b] = 1
                            queue.append(b)
                keep_below = below[hi]       # partners stay under hi
                for a in larger[i]:
                    if dom[a] & ~keep_below:
                        nd = dom[a] & keep_below
                        if nd == 0:
                            return False
                        dom[a] = nd
                        dirty.add(row_of[a])
                        dirty.add(col_of[a])
                        if not inqueue[a]:
                            inqueue[a] = 1
                            queue.append(a)
            # Hidden singles in the units that changed.
            scan = dirty
            dirty = set()
            changed = False
            for u in scan:
                unit = units[u]
                seen_once = 0
                seen_more = 0
                for i in unit:
                    d = dom[i]
                    seen_more |= seen_once & d
                    seen_once |= d
                singles = seen_once & ~seen_more
                if singles:
                    for i in unit:
                        d = dom[i]
                        if d & singles and d & (d - 1):
                            nd = d & singles
                            if nd & (nd - 1):
                                return False  # two values, one cell
                            dom[i] = nd
                            changed = True
                            dirty.add(row_of[i])
                            dirty.add(col_of[i])
                            if not inqueue[i]:
                                inqueue[i] = 1
                                queue.append(i)
            if not changed and not queue:
                return True

    def search(dom):
        # Branch cell: fewest candidates; among those, the most
        # undecided neighbours (the most constraining guess).
        best_count = 99
        cands = []
        for i in range(cells):
            cnt = POPCOUNT[dom[i]]
            if 1 < cnt < best_count:
                best_count = cnt
                cands = [i]
            elif cnt == best_count:
                cands.append(i)
        if not cands:
            return dom
        if len(cands) == 1:
            best = cands[0]
        else:
            best = max(cands, key=lambda i: sum(
                1 for p in peers[i] if POPCOUNT[dom[p]] > 1))
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            child = dom[:]
            child[best] = bit
            if propagate(child, [best], {row_of[best], col_of[best]}):
                solved = search(child)
                if solved is not None:
                    return solved
        return None

    dom = [full] * cells
    for i, v in enumerate(grid):
        if v:
            dom[i] = 1 << (v - 1)
    # Seed with every cell so inequalities trim even where no given
    # touches them, and scan every unit once.
    if not propagate(dom, list(range(cells)), set(range(2 * n))):
        raise ValueError("unsatisfiable puzzle")
    solved = search(dom)
    if solved is None:
        raise ValueError("unsatisfiable puzzle")
    return [BIT_VALUE[d] for d in solved]


def run(data):
    nums = list(map(int, data.split()))
    pos = 1
    out = []
    for _ in range(nums[0]):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        grid = nums[pos:pos + n * n]
        pos += n * n
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        solved = solve(n, grid, ineqs)
        for r in range(n):
            out.append(" ".join(map(str, solved[r * n:(r + 1) * n])))
    return "\n".join(out) + "\n"


def main():
    # Grading: the only file in /input is the case, answer to
    # /output/<id>.out.  By hand (the brief's sample): stdin -> stdout.
    try:
        names = [f for f in os.listdir("/input") if f.endswith(".in")]
    except OSError:
        names = []
    if names:
        name = sorted(names)[0]
        with open("/input/" + name, "rb") as fh:
            data = fh.read()
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + name[:-3] + ".out", "w") as fh:
            fh.write(run(data))
    else:
        sys.stdout.write(run(sys.stdin.buffer.read()))


if __name__ == "__main__":
    main()
