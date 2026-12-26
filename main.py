#!/usr/bin/env python3
"""Exact minimum set cover (U <= 40, M <= 64), stdlib only.

Method: maximal-set filtering, greedy upper bound, then iterative-deepening
DFS (k = lower bound, k+1, ...) branching on the uncovered element with the
fewest covering sets. Pruning: ceil(popcount / max gain) bound, a greedy
dual-feasible (fractional packing) bound, candidate dominance, and a memo of
uncovered masks that already failed for a given remaining budget.
"""
import os
import sys

sys.setrecursionlimit(10000)


def solve_instance(U, masks):
    full = (1 << U) - 1
    # Dedupe, drop empties, keep only maximal sets (a subset of another set
    # can always be swapped for the larger one without hurting a cover).
    uniq = sorted({m for m in masks if m}, key=lambda m: -m.bit_count())
    sets = []
    for m in uniq:
        for s in sets:
            if m & ~s == 0:
                break
        else:
            sets.append(m)
    union = 0
    for s in sets:
        union |= s
    if union != full:
        return -1
    if full == 0:
        return 0

    M = len(sets)
    elem_sets = [[] for _ in range(U)]
    for i, s in enumerate(sets):
        m = s
        while m:
            b = m & -m
            elem_sets[b.bit_length() - 1].append(i)
            m ^= b
    # Static element order for the dual bound: fewest candidates first.
    dual_order = sorted(range(U), key=lambda e: len(elem_sets[e]))

    # Greedy upper bound (largest gain first, deterministic tie-break).
    uncovered = full
    ub = 0
    while uncovered:
        best_gain = -1
        best_mask = 0
        for s in sets:
            g = (s & uncovered).bit_count()
            if g > best_gain:
                best_gain = g
                best_mask = s
        uncovered &= ~best_mask
        ub += 1

    def dual_bound(uncovered, limit):
        """Greedy dual-feasible weights: valid lower bound on sets needed.

        Assign each uncovered element weight = min slack over sets covering
        it, so every set's total weight stays <= 1; the weight sum bounds
        any cover from below. Early-exits once it exceeds `limit`.
        """
        loads = [0.0] * M
        total = 0.0
        for e in dual_order:
            if not (uncovered >> e) & 1:
                continue
            w = 1.0
            for i in elem_sets[e]:
                slack = 1.0 - loads[i]
                if slack < w:
                    w = slack
                    if w <= 0.0:
                        break
            if w > 1e-12:
                total += w
                if total > limit:
                    return total
                for i in elem_sets[e]:
                    loads[i] += w
        return total

    root_lb = dual_bound(full, ub)
    import math
    lb = max(1, math.ceil(root_lb - 1e-9))
    if lb >= ub:
        return ub

    failed = {}  # uncovered mask -> largest remaining budget proven impossible

    def dfs(uncovered, k):
        if uncovered == 0:
            return True
        if k <= 0:
            return False
        prev = failed.get(uncovered)
        if prev is not None and prev >= k:
            return False
        pc = uncovered.bit_count()
        if pc <= k:
            # Each remaining set can cover at least one new element, and any
            # single uncovered element is coverable, so k sets suffice iff
            # we can pick one set per element -- always possible here since
            # every element lies in some set. But one set may cover several,
            # so pc <= k is sufficient.
            return True
        # Branch element: fewest covering sets (static count), tie-break by
        # smallest index for determinism. Also track max gain for LB1.
        branch_e = -1
        branch_n = 10 ** 9
        m = uncovered
        while m:
            b = m & -m
            e = b.bit_length() - 1
            n = len(elem_sets[e])
            if n < branch_n:
                branch_n = n
                branch_e = e
                if n == 1:
                    break
            m ^= b
        cands = []
        for i in elem_sets[branch_e]:
            part = sets[i] & uncovered
            cands.append((part.bit_count(), part))
        # LB1 needs the max gain over ALL sets, not just branch candidates:
        # a cover may use a set that does not contain the branch element.
        max_gain = 0
        for s in sets:
            g = (s & uncovered).bit_count()
            if g > max_gain:
                max_gain = g
        if (pc + max_gain - 1) // max_gain > k:
            failed[uncovered] = k
            return False
        if dual_bound(uncovered, k) > k + 1e-9:
            failed[uncovered] = k
            return False
        # Drop dominated candidates, try largest gain first.
        cands.sort(key=lambda t: -t[0])
        kept = []
        for g, part in cands:
            for _, kp in kept:
                if part & ~kp == 0:
                    break
            else:
                kept.append((g, part))
        for _, part in kept:
            if dfs(uncovered & ~part, k - 1):
                return True
        if failed.get(uncovered, -1) < k:
            failed[uncovered] = k
        return False

    for k in range(lb, ub):
        if dfs(full, k):
            return k
    return ub


def main():
    in_dir = "/input" if os.path.isdir("/input") else "./input"
    out_dir = "/output" if os.path.isdir("/output") else "./output"
    names = sorted(f for f in os.listdir(in_dir) if f.endswith(".in"))
    if not names:
        return
    name = names[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        data = fh.read()
    it = iter(map(int, data.split()))
    t = next(it, 0)
    out_lines = []
    for _ in range(t):
        U = next(it)
        M = next(it)
        masks = []
        for _ in range(M):
            k = next(it)
            mask = 0
            for _ in range(k):
                mask |= 1 << next(it)
            masks.append(mask)
        out_lines.append(str(solve_instance(U, masks)))
    os.makedirs(out_dir, exist_ok=True)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as fh:
        fh.write("\n".join(out_lines) + "\n")


if __name__ == "__main__":
    main()
