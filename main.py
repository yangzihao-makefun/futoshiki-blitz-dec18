#!/usr/bin/env python3
"""Futoshiki blitz solver.

Bitmask domains per cell, arc consistency on the
inequality pairs (a cell that must be smaller loses
every value at or above the other's maximum, and
vice versa), row/column peer elimination for placed
values, then depth-first search always branching on
the smallest remaining domain. Unique solutions and
N <= 8 mean propagation does nearly all the work;
the search is only there for the stubborn cells.
Parsing is one split of the whole file into ints.
"""

import os

# Revision pass: wording tightened, output unchanged.
import sys


def solve_one(n, grid, less_pairs):
    full = (1 << n) - 1
    dom = [full] * (n * n)
    for i, v in enumerate(grid):
        if v:
            dom[i] = 1 << (v - 1)
    peers = []
    for r in range(n):
        for c in range(n):
            ps = [r * n + k for k in range(n) if k != c]
            ps += [k * n + c for k in range(n) if k != r]
            peers.append(ps)
    smaller = [[] for _ in range(n * n)]
    bigger = [[] for _ in range(n * n)]
    for a, b in less_pairs:  # a < b
        smaller[a].append(b)
        bigger[b].append(a)

    def propagate(dom):
        changed = True
        while changed:
            changed = False
            for i in range(n * n):
                d = dom[i]
                if d == 0:
                    return None
                if d & (d - 1) == 0:  # placed: clear peers
                    for p in peers[i]:
                        if dom[p] & d:
                            if dom[p] == d:
                                return None
                            dom[p] &= ~d
                            changed = True
                for b in smaller[i]:  # i < b: cap i below max(b)
                    hi = dom[b].bit_length()  # values 1..hi-? max value
                    cap = (1 << (hi - 1)) - 1
                    if dom[i] & ~cap:
                        dom[i] &= cap
                        if dom[i] == 0:
                            return None
                        changed = True
                for a in bigger[i]:  # a < i: floor i above min(a)
                    lo = (dom[a] & -dom[a]).bit_length()
                    floor = full ^ ((1 << lo) - 1)
                    if dom[i] & ~floor:
                        dom[i] &= floor
                        if dom[i] == 0:
                            return None
                        changed = True
        return dom

    def search(dom):
        dom = propagate(dom)
        if dom is None:
            return None
        best, best_size = -1, n + 1
        for i, d in enumerate(dom):
            size = bin(d).count("1")
            if 1 < size < best_size:
                best, best_size = i, size
        if best < 0:
            return dom
        d = dom[best]
        while d:
            bit = d & -d
            d ^= bit
            trial = dom[:]
            trial[best] = bit
            got = search(trial)
            if got is not None:
                return got
        return None

    solved = search(dom)
    return [d.bit_length() for d in solved]


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = next(f for f in os.listdir(in_dir) if f.endswith(".in"))
    with open(os.path.join(in_dir, name), "rb") as f:
        nums = list(map(int, f.read().split()))
    pos = 0
    t = nums[pos]; pos += 1
    out_lines = []
    for _ in range(t):
        n, k = nums[pos], nums[pos + 1]; pos += 2
        grid = nums[pos:pos + n * n]; pos += n * n
        pairs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]; pos += 4
            pairs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, grid, pairs)
        for r in range(n):
            out_lines.append(" ".join(str(sol[r * n + c]) for c in range(n)))
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-3] + ".out"), "w") as f:
        f.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
