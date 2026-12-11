#!/usr/bin/env python3
"""Check the first-sum form of the excess identity at fixed rational values.

Run python3 excess.py with Python 3.10 or later. The output is JSON.
All three firms initially rank their own worker first. Suffix orders are
uniform and worker scores of untried pairs are independent uniforms.
The fixed initial thresholds are rational. This is a restricted finite
example, not a proof of either the identity or the limiting distribution.
"""
from fractions import Fraction as F
from itertools import permutations, product
from math import factorial, prod
import json


def prefixes(n, i, target):
    """Lists from just after the initial partner up to the candidate."""
    if target == i:
        return [()]
    # No sink can occur before the new partner in a stable assignment.
    other = [j for j in range(n) if j not in (i, target)]
    return [p + (target,) for k in range(len(other) + 1)
            for p in permutations(other, k)]


def quadrature(threshold, changed):
    """Lebesgue integration on [0,threshold] for a new partner score."""
    if not changed:
        return [(threshold, F(1))]
    # Each of the other two rows contributes at most a linear factor in
    # this score. The row currently holding this worker contributes none.
    # Thus Simpson's rule (exact through degree three) integrates exactly.
    return [(F(0), threshold / 6), (threshold / 2, 4 * threshold / 6),
            (threshold, threshold / 6)]


def successor(target, available, initial, current, theta):
    """Weight for the target to be the next willing worker on this row.

    The row multiplier for the terminal trial is applied by the caller.
    An earlier worker j must either be initially unwilling or be currently
    unwilling and pass the survival test. Unmatched workers always stop
    the search. Each has a distinct label at least len(initial).
    """
    if target not in available:
        return F(0)
    mass = F(0)
    for order in permutations(available):
        weight = current[target]
        for k in order[:order.index(target)]:
            if k >= len(initial):
                weight = F(0)
                break
            weight *= 1 - current[k] - theta * (initial[k] - current[k])
        mass += weight
    return mass / factorial(len(available))


def determinant(matrix):
    n = len(matrix)
    total = F(0)
    for perm in permutations(range(n)):
        inversions = sum(a > b for i, a in enumerate(perm) for b in perm[i + 1:])
        total += (-1)**inversions * prod(matrix[i][perm[i]] for i in range(n))
    return total


def check(initial, d, u, z):
    n = len(initial)
    if n != 3 or d < 1:
        raise ValueError("This check uses three firms and a positive surplus.")
    totals = [F(0)] * 3
    count = 0
    for J in permutations(range(n)):
        moved = [i != J[i] for i in range(n)]
        nodes = [quadrature(initial[i], moved[i]) for i in range(n)]
        rowlists = [prefixes(n, i, J[i]) for i in range(n)]
        for sample in product(*nodes):
            current = [v for v, _ in sample]
            base = u**sum(moved) * prod(weight for _, weight in sample)
            for rows in product(*rowlists):
                count += 1
                mass = base
                for row in rows:
                    # The original partner is first. All further labels
                    # are sampled uniformly without replacement.
                    mass /= prod(n + d - 1 - h for h in range(len(row)))
                    # Moving the omitted first trial to the new terminal
                    # partner leaves the number of paid trials unchanged.
                    for j in row[:-1]:
                        mass *= 1 - initial[j] + z * (initial[j] - current[j])
                for variant in range(3):
                    # Variant 1 also tests the unchanged row's terminal.
                    # Variant 2 omits failed trials in the continuation.
                    theta = F(0) if variant == 2 else 1 - z
                    mat = []
                    for i, row in enumerate(rows):
                        left = [j for j in range(n + d) if j != i and j not in row]
                        v = z if moved[i] else u * (z if variant == 1 else 1)
                        mat.append([
                            int(i == h) - v * successor(J[h], left, initial, current, theta)
                            for h in range(n)
                        ])
                    totals[variant] += mass * determinant(mat)
    if count != 541 or totals[0] != 1 or 1 in totals[1:]:
        raise ArithmeticError((d, count, totals))
    return {
        "n": n, "d": d, "initial_thresholds": list(map(str, initial)),
        "u": str(u), "z": str(z), "prefix_quadrature_combinations": count,
        "excess_identity": str(totals[0]),
        "wrong_unchanged_terminal_trial": str(totals[1]),
        "wrong_no_suffix_absorption": str(totals[2]),
    }


if __name__ == "__main__":
    thresholds = [F(1, 2), F(2, 3), F(3, 5)]
    print(json.dumps([check(thresholds, d, F(2, 3), F(3, 5)) for d in (1, 2)],
                     indent=2))
