# Minimum Set Cover — exact solver

[![make.fun bounty](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/4rland/makefun-u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/4rland/makefun-u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

Exact minimum set cover for universes up to 40 elements and 64 subsets,
in pure Python 3.13 stdlib (no network, deterministic).

## Approach

- Subsets as Python int bitmasks; empty/duplicate/dominated (subset of
  another subset) sets are dropped up front.
- Greedy largest-gain cover gives an upper bound.
- A greedy dual-feasible weighting (fractional packing) gives a lower
  bound; iterative deepening then tests k = LB, LB+1, ... with DFS.
- Branching picks the uncovered element with the fewest covering sets
  (exact-cover style), tries candidates largest-gain first, drops
  dominated candidates, and prunes with the ceil(popcount / max-gain)
  bound, the dual bound, and a memo of failed uncovered masks.
- Returns -1 when some element is in no subset.

## I/O

Reads the single `/input/<id>.in` file (fallback `./input`), writes
`/output/<id>.out` (fallback `./output`) with one answer per instance:
the minimum number of subsets covering the universe, or -1 if impossible.

Run: `python3 main.py`
