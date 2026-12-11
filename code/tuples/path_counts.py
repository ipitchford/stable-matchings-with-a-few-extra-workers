#!/usr/bin/env python3
"""Check ordered-tuple counting by two exact combinatorial enumerations.

No scores or blocking integrals enter this test. We count abstract tuples
of matchings with compatible orders on their partner edges. Every transition
count vector is checked separately, including vectors with no simple wiring.
Run with Python 3.10 or later, using only the standard library.
"""
from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, permutations, product
from math import factorial, prod
import json


def paths(full, start=0):
    """Increasing paths of subsets from start to full, encoded as bit masks."""
    if start == full:
        yield ()
    else:
        for end in range(start + 1, full + 1):
            if start & end == start:
                for tail in paths(full, end):
                    yield ((start, end),) + tail


def word_count(items):
    """Number of ordered words with this multiset of letters."""
    return factorial(len(items)) // prod(factorial(j) for j in Counter(items).values())


def transition_groups(n, r):
    """List path multisets for each transition count vector."""
    groups = defaultdict(list)
    for rows in combinations_with_replacement(paths((1 << r) - 1), n):
        hits = defaultdict(list)
        for i, row in enumerate(rows):
            for edge in row:
                hits[edge].append(i)
        key = tuple(sorted((edge, len(ids)) for edge, ids in hits.items()))
        slots = tuple(tuple(hits[edge]) for edge, _ in key)
        groups[key].append((word_count(rows), slots))
    return groups


def simple_count(left, right):
    """Number of transition bijections with no repeated pair of agents."""
    # Each used pair is a bit in a row mask. Reject on its second occurrence.
    used = [0] * (1 + max(i for row in left for i in row))

    def visit(t):
        if t == len(left):
            return 1
        result = 0
        for choices in permutations(right[t]):
            pairs = tuple(zip(left[t], choices))
            if any(used[i] & (1 << j) for i, j in pairs):
                continue
            for i, j in pairs:
                used[i] |= 1 << j
            result += visit(t + 1)
            for i, j in pairs:
                used[i] ^= 1 << j
        return result

    return visit(0)


def direct(n, r):
    """Choose actual matchings and partner orders, fixing the first matching.

    For each worker require that the firm-side comparison of partners across
    indices induces a strict, consistent reversed worker order. This check uses
    pairwise comparisons and does not solve the transition bijection problem.
    """
    possible = list(permutations(range(n)))
    hist = Counter()
    for rest in product(possible, repeat=r - 1):
        matchings = (possible[0],) + rest
        rows = tuple(zip(*matchings))
        inverse = [tuple(m.index(j) for j in range(n)) for m in matchings]
        for order in product(*(permutations(sorted(set(row))) for row in rows)):
            comparisons = [set() for _ in range(n)]
            feasible = True
            for a, b in combinations(range(r), 2):
                for i, j in enumerate(matchings[a]):
                    if matchings[b][i] == j:
                        continue
                    other = inverse[b][j]
                    before = order[i].index(j) < order[i].index(matchings[b][i])
                    agrees = order[other].index(matchings[a][other]) < order[other].index(j)
                    if before != agrees:
                        feasible = False
                        break
                    comparisons[j].add((i, other) if before else (other, i))
                if not feasible:
                    break
            if not feasible:
                continue
            for j, relation in enumerate(comparisons):
                labels = set(m[j] for m in inverse)
                if not any(all(o.index(i) < o.index(h) for i, h in relation)
                           for o in permutations(labels)):
                    feasible = False
                    break
            if not feasible:
                continue
            hits = Counter()
            for row, o in zip(rows, order):
                previous = 0
                for j in o:
                    after = previous | sum(1 << h for h, w in enumerate(row) if w == j)
                    hits[previous, after] += 1
                    previous = after
            hist[tuple(sorted(hits.items()))] += 1
    return hist


def run(n, r):
    groups = transition_groups(n, r)
    unrestricted = 0
    wiring = Counter()
    for key, assignments in groups.items():
        counts = Counter()
        for (a, _), size in key:
            if a:
                counts[a] += size
        product_edges = prod(factorial(size) for _, size in key)
        total = sum(weight for weight, _ in assignments)
        if total * product_edges != factorial(n) * prod(factorial(j) for j in counts.values()):
            raise AssertionError(('path count', n, r, key))
        unrestricted += total * total * product_edges
        for left_weight, left in assignments:
            for right_weight, right in assignments:
                simple = simple_count(left, right)
                if simple:
                    wiring[key] += left_weight * right_weight * simple
    pairs = direct(n, r)
    if wiring != Counter({key: value * factorial(n) for key, value in pairs.items()}):
        raise AssertionError(('direct count', n, r))
    return dict(n=n, r=r, transition_vectors=len(groups), nonzero_vectors=len(wiring),
                ordered_firm_paths=sum(w for group in groups.values() for w, _ in group),
                unrestricted=unrestricted, simple=sum(wiring.values()),
                first_matching_fixed=sum(pairs.values()))


if __name__ == '__main__':
    print(json.dumps([run(n, r) for n, r in ((3, 3), (3, 4), (4, 3))], indent=2))
