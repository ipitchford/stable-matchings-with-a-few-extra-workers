#!/usr/bin/env python3
"""Independent finite checks for random stable matching, using only Python.

Run with python3 audit.py. The two computations use different sample spaces.
The rank calculation fixes firm 0's list by relabelling workers. The score
calculation integrates Atashbar's Lemma 3.1 (Hexagon 2611.01507v1) directly.
No quadrature, simulation or external data. No asymptotic claim is tested.
"""
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import factorial
import json


def require(condition, detail):
    if not condition:
        raise AssertionError(detail)


def cycles(successor):
    """Nontrivial cycles in a partial functional graph. None means exit."""
    seen = set()
    for start in range(len(successor)):
        path = []
        vertex = start
        while vertex is not None and vertex not in seen:
            seen.add(vertex)
            path.append(vertex)
            vertex = successor[vertex]
        if vertex in path:
            cycle = path[path.index(vertex):]
            if len(cycle) > 1:
                yield cycle


def orientations(first, second, firms, workers):
    """Count the firms moving in each orientation. Check uniformity per cycle."""
    inverse = {j: i for i, j in enumerate(first)}
    require(set(inverse) == set(second), 'different unmatched workers')
    sigma = [inverse[j] for j in second]
    a = b = 0
    for c in cycles(sigma):
        i = c[0]
        forward = firms[i][first[i]] < firms[i][second[i]]
        for i in c:
            j = second[i]
            require((firms[i][first[i]] < firms[i][j]) == forward, 'firm type')
            require((workers[j][i] < workers[j][inverse[j]]) == forward, 'worker type')
        if forward:
            a += len(c)
        else:
            b += len(c)
    return (a, b)


def exposed(m, firms, workers, reverse=False):
    """Successor cycles, indexed by current pairs. Smaller ranks are better.

    Each proposer chooses the best worse partner who would accept. In the
    forward direction an unmatched worker accepts and ends the path. In
    reverse only matched workers can move to less preferred partners.
    """
    owner = {j: i for i, j in enumerate(m)}
    edges = []
    for i, j in enumerate(m):
        if reverse:
            r = workers[j]
            options = (k for k, w in enumerate(m)
                       if r[k] > r[i] and firms[k][j] < firms[k][w])
            edges.append(min(options, key=r.__getitem__, default=None))
        else:
            r = firms[i]
            options = (w for w in range(len(r)) if r[w] > r[j] and
                       (w not in owner or workers[w][i] < workers[w][owner[w]]))
            edges.append(owner.get(min(options, key=r.__getitem__, default=None)))
    return list(cycles(edges))


def flips(m, rotations, reverse=False):
    """All subset flips, with the simultaneous flip last."""
    for bits in product((0, 1), repeat=len(rotations)):
        z = list(m)
        for use, c in zip(bits, rotations):
            if use:
                for i, k in zip(c, c[1:] + c[:1]):
                    if reverse:
                        z[k] = m[i]
                    else:
                        z[i] = m[k]
        yield tuple(z)


def check_lattice(stable, firms, workers):
    """Check endpoint, distance, successor, subset and Boolean claims."""
    require(bool(stable), 'no stable injection')
    n = len(firms)
    first = tuple(min((m[i] for m in stable), key=firms[i].__getitem__) for i in range(n))
    last = tuple(max((m[i] for m in stable), key=firms[i].__getitem__) for i in range(n))
    require(first in stable and last in stable, 'firm extrema not attained')
    for m in stable:
        require(set(m) == set(first), 'image invariance')
        for i, j in enumerate(m):
            require(workers[j][last.index(j)] <= workers[j][i]
                    <= workers[j][first.index(j)], 'worker extrema')
    varying_firms = sum(len({m[i] for m in stable}) > 1 for i in range(n))
    varying_workers = sum(len({m.index(j) for m in stable}) > 1 for j in first)
    distance = sum(i != j for i, j in zip(first, last))
    require(distance == varying_firms == varying_workers, 'endpoint distance')
    for m in stable:
        for reverse, target in ((False, last), (True, first)):
            rotations = exposed(m, firms, workers, reverse)
            require((not rotations) == (m == target), 'cycle-free endpoint')
            subset = list(flips(m, rotations, reverse))
            require(len(set(subset)) == 2**len(rotations), 'duplicate flips')
            require(set(subset) <= stable, 'unstable subset flip')
            if m == first and not reverse:
                boolean = not exposed(subset[-1], firms, workers)
                require(boolean == (set(subset) == stable), 'Boolean test')
                count = len(rotations)
    return distance, count, boolean


def ranked_profiles(n, d):
    """Exhaust all profiles modulo worker labels, with direct blocking tests.

    For each worker profile, precalculate the set of injections compatible
    with each individual firm's list. A bit is set precisely when that firm
    cannot participate in a blocking pair, including with an unmatched worker.
    """
    w = n + d
    injections = list(permutations(range(w), n))
    owners = [{j: i for i, j in enumerate(m)} for m in injections]
    lists = list(permutations(range(w)))  # rank vectors
    for workers in product(permutations(range(n)), repeat=w):
        masks = []
        for i in range(n):
            accepts = [[j for j, r in enumerate(workers)
                        if j not in owner or r[i] < r[owner[j]]] for owner in owners]
            masks.append([sum(1 << t for t, m in enumerate(injections)
                              if all(f[m[i]] < f[j] for j in accepts[t]))
                          for f in lists])
        for tail in product(range(len(lists)), repeat=n - 1):
            active = masks[0][0]
            for i, k in enumerate(tail, 1):
                active &= masks[i][k]
            stable = set()
            while active:
                bit = active & -active
                stable.add(injections[bit.bit_length() - 1])
                active ^= bit
            yield stable, (lists[0],) + tuple(lists[k] for k in tail), workers


def enumerate_ranks(n, d):
    classes = Counter()
    summary = Counter()
    for stable, firms, workers in ranked_profiles(n, d):
        distance, count, boolean = check_lattice(stable, firms, workers)
        summary[len(stable), distance, count, boolean] += 1
        for m in stable:
            for z in stable:
                classes[orientations(m, z, firms, workers)] += 1
    size = sum(summary.values())
    require(size == factorial(n + d)**(n - 1) * factorial(n)**(n + d), 'sample size')
    return {key: Fraction(value, size) for key, value in classes.items()}, summary


def score_integral(sigma, kind, d):
    """Integrate the product for a fixed oriented permutation.

    Each vertex has a high score H and, if moved, a low score L < H.
    For a monomial H^a L^b the local integral is B(a+b+2,d+1)/(b+1)
    on the firm side, with d=0 on the worker side. Stationary vertices
    instead contribute B(a+1,d+1). B denotes the Euler beta function.
    """
    n = len(sigma)
    # Coordinates 2v and 2v+1 are H and L. Firms precede workers.
    def coords(v, k):
        hi = 2*v
        lo = hi + int(k != 0)
        return (lo, hi, lo) if k == 1 else (hi, lo, lo)

    poly = Counter({(0,)*(4*n): 1})
    for i in range(n):
        x, xx, xmin = coords(i, kind[i])
        for j in range(n):
            if j in (i, sigma[i]):
                continue
            y, yy, ymin = coords(n+j, -kind[j])
            updated = poly.copy()
            for exponents, coeff in poly.items():
                for a, b, sign in ((x, y, -1), (xx, yy, -1), (xmin, ymin, 1)):
                    term = list(exponents)
                    term[a] += 1
                    term[b] += 1
                    updated[tuple(term)] += sign*coeff
            poly = Counter({key: val for key, val in updated.items() if val})
    total = Fraction()
    for exp, coeff in poly.items():
        term = Fraction(coeff)
        for v in range(2*n):
            a, b = exp[2*v:2*v+2]
            power = a + b + int(kind[v % n] != 0)
            q = d if v < n else 0
            term *= Fraction(factorial(power)*factorial(q),
                             (b+1)*factorial(power+q+1))
        total += term
    return total


def enumerate_scores(n, d):
    classes = Counter()
    multiplicity = factorial(n + d)//factorial(d)
    for sigma in permutations(range(n)):
        components = list(cycles(sigma))
        for pattern in product((-1, 1), repeat=len(components)):
            kind = [0]*n
            for c, sign in zip(components, pattern):
                for i in c:
                    kind[i] = sign
            key = (kind.count(1), kind.count(-1))
            classes[key] += multiplicity * score_integral(sigma, kind, d)
    for (a, b), p in classes.items():
        require(p == classes[b, a], 'asymmetric oriented classes')
    return dict(classes)


def two_cycles():
    """Check the nonvacuous two-cycle case, and a dependency between cycles."""
    firms = [(0, 1, 2, 3, 4), (1, 0, 2, 3, 4), (2, 3, 0, 1, 4), (2, 3, 1, 0, 4)]
    workers = [(1, 0, 2, 3), (0, 1, 2, 3), (2, 3, 1, 0), (2, 3, 0, 1), (0, 1, 2, 3)]
    answers = []
    for dependent in (False, True):
        if dependent:
            firms[0] = (0, 2, 1, 3, 4)
            workers[2] = (1, 3, 2, 0)
        stable = {m for m in permutations(range(5), 4) if all(
            firms[i][j] >= firms[i][m[i]] or
            (j in m and workers[j][i] >= workers[j][m.index(j)])
            for i in range(4) for j in range(5))}
        stats = check_lattice(stable, firms, workers)
        require(stats == ((4, 1, False) if dependent else (4, 2, True)), 'constructed market')
        require(len(stable) == (3 if dependent else 4), 'constructed count')
        answers.append(sorted(stable))
    return answers


def run():
    result = {'two_cycle_examples': two_cycles(), 'exhaustive': []}
    for n, d in ((2, 1), (2, 2), (2, 3), (3, 1)):
        observed, summary = enumerate_ranks(n, d)
        predicted = enumerate_scores(n, d)
        require(observed == predicted, (n, d, observed, predicted))
        reps = sum(summary.values())
        result['exhaustive'].append(dict(
            n=n, d=d, representatives=reps, profiles=reps*factorial(n+d),
            mean=str(observed[0, 0]), second_moment=str(sum(observed.values())),
            classes={f'{a},{b}': str(v) for (a, b), v in sorted(observed.items())},
            histogram=[dict(S=s, distance=h, exposed=r, boolean=b, representatives=v)
                       for (s, h, r, b), v in sorted(summary.items())]))
    # Four firms are the first case with equal and mixed nonempty cycle types.
    sigma = (1, 0, 3, 2)
    equal = score_integral(sigma, (1, 1, 1, 1), 1)
    mixed = score_integral(sigma, (1, 1, -1, -1), 1)
    require(equal == Fraction(98267569, 17199267840000), 'Atashbar equal types')
    require(mixed == Fraction(674041, 268738560000), 'Atashbar mixed types')
    result['fixed_pair_n4_d1'] = dict(equal=str(equal), mixed=str(mixed))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == '__main__':
    run()
