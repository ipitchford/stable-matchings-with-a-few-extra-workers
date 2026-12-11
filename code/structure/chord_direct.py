#!/usr/bin/env python3
"""Reproduce the independent blocking-pair check in review-moments.md.

Run python3 chord_direct.py > chord_direct.json. Standard library, Python 3.10+.
No compressed bit states, rotations or random sampling are used in counting.
Each permutation is tested in a market with one helper label per marked
label. Histograms count permutations, not random preference profiles.
"""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import comb, factorial, prod
import json


def preferences(sigma):
    """Lists in descending preference order. Label i starts with worker i.

    Subdivide each prescribed arc i -> sigma[i] with helper m+i. Extra
    offers go from even marked labels to their odd successors. A firm puts
    its old partner first, its extra offer if any second and its terminal
    partner last among the displayed options. A worker prefers her terminal
    firm to the extra offer, then her initial firm.

    To complete each firm's list append a single common unmatched worker
    and then all other workers in increasing order. Complete each worker's
    list by appending the other firms in increasing order. The unmatched
    worker may use increasing order. No original worker can be unmatched
    in a stable outcome since her original firm ranks her first. Hence the
    extra worker is unmatched, and a firm assigned below that worker would
    block with her. This justifies the displayed candidate lists exactly.
    """
    m = len(sigma)
    n = 2 * m
    terminal = list(range(m, n)) + list(sigma)
    extra = {j: j + 1 for j in range(0, m, 2)}
    rows = [[i] + ([extra[i]] if i in extra else []) + [terminal[i]]
            for i in range(n)]
    columns = [[terminal.index(j)] + ([j - 1] if j < m and j % 2 else []) + [j]
               for j in range(n)]
    return rows, columns


def count(sigma):
    rows, columns = preferences(sigma)
    n = len(rows)
    rank = [{i: pos for pos, i in enumerate(col)} for col in columns]
    feasible = stable = 0
    for partners in product(*rows):
        if len(set(partners)) != n:
            continue
        feasible += 1
        owner = [0] * n
        for firm, worker in enumerate(partners):
            owner[worker] = firm
        # Only a worker preferred by the firm to its current partner can
        # block. A smaller position in the worker's order means better.
        if any(rank[j][i] < rank[j][owner[j]]
               for i, row in enumerate(rows)
               for j in row[:row.index(partners[i])]):
            continue
        stable += 1
    return prod(map(len, rows)), feasible, stable


def square_sum(ell):
    """Independent expected total from the two-copy simplex integral."""
    return sum(Fraction(comb(ell, h) * (-2)**h * factorial(h)**2
                        * factorial(2 * ell + 3), factorial(2 * h + 3))
               for h in range(ell + 1))


def check(ell):
    hist = Counter()
    candidates = feasible = 0
    for sigma in permutations(range(2 * ell)):
        tried, matched, stable = count(sigma)
        if stable < 1 or stable > matched or matched > tried:
            raise ArithmeticError((sigma, tried, matched, stable))
        candidates += tried
        feasible += matched
        hist[stable] += 1
    sums = [sum(n * value**p for value, n in hist.items()) for p in range(5)]
    if sums[:3] != [factorial(2 * ell), factorial(2 * ell + 1), square_sum(ell)]:
        raise ArithmeticError((ell, sums))
    return {
        "ell": ell,
        "permutations": sums[0],
        "candidate_assignments": candidates,
        "assignments_without_collisions": feasible,
        "assignments_rejected_for_blocking": feasible - sums[1],
        "F_histogram": dict(sorted(hist.items())),
        **{f"sum_F_power_{p}": sums[p] for p in range(1, 5)},
    }


if __name__ == "__main__":
    print(json.dumps({"status": "PASS",
                      "results": [check(ell) for ell in range(4)]}, indent=2))
