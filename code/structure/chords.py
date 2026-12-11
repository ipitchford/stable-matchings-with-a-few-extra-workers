#!/usr/bin/env python3
"""Exact tests for the endpoint permutation with disjoint directed chords.

Python 3.10+, standard library only. Run python3 chords.py > chords.json.
At each chord the vertices are A=2*i (firm), B=2*i+1 (worker).
Loops in the compressed permutation and parallel chord/arc pairs are allowed.
For each moment p, attach a subset of p coordinates to every arc.
Any chord increases the sum over colours of the number of pairs of ones
unless all discordant input bits point the same way. Only the terms with
comparable input subsets, which preserve that sum, can enter a permutation.
The direct count uses all permutations and all outgoing transition bit vectors.
A separate calculation enumerates replicated local states and integrates the
resulting homogeneous polynomials exactly. No simulation or floating point.
"""
def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import comb, factorial, prod
import json


def direct_F(sigma):
    """Bits are indexed by arc tail. The chord-use bit is forced at A."""
    n = len(sigma)
    value = 0
    for outgoing in product((0, 1), repeat=n):
        incoming = [None] * n
        for i, j in enumerate(sigma):
            incoming[j] = outgoing[i]
        for A in range(0, n, 2):
            B = A + 1
            use = incoming[A] - outgoing[A]
            if use not in (0, 1) or incoming[B] + use != outgoing[B]:
                break
            if incoming[A] > outgoing[B]:  # Both endpoints prefer the chord.
                break
        else:
            value += 1
    return value


def local_polynomial(p):
    """Return a Counter from colour-exponent tuples to integer coefficients."""
    colours = list(product((0, 1), repeat=p))
    def exponents(pair):
        return tuple(pair.count(c) for c in colours)
    def comparable(a,b):
        return all(i<=j for i,j in zip(a,b)) or all(i>=j for i,j in zip(a,b))
    def potential(pair):
        return sum(comb(sum(bits),2) for bits in pair)
    states = [(0,0,0), (0,1,0), (1,1,0), (1,1,1)]
    polynomial = Counter()
    rejected = []
    for replicated in product(states, repeat=p):
        x, y, used = zip(*replicated)
        inputs = (x, tuple(b-c for b,c in zip(y,used)))
        outputs = (tuple(a-c for a,c in zip(x,used)), y)
        gain = replicated.count((0,1,0))*replicated.count((1,1,1))
        _check(potential(outputs)-potential(inputs) == gain)
        if gain:
            _check(not comparable(*inputs))
            rejected.append(replicated)
        else:
            _check(sorted(inputs) == sorted(outputs) and comparable(*inputs))
            polynomial[exponents(inputs)] += 1
    predicted = Counter(exponents(pair) for pair in product(colours,repeat=2)
                        if comparable(*pair))
    _check(polynomial == predicted and len(rejected) == 4**p - 2*3**p + 2**p)
    return polynomial


def polynomial_sums(p, bound):
    """Sum factorials over the colour counts of all balanced local labellings."""
    base = local_polynomial(p)
    power = Counter({(0,)*(2**p): 1})
    values = []
    for ell in range(bound+1):
        count = sum(coeff*prod(factorial(i) for i in exponent)
                    for exponent, coeff in power.items())
        ratio = Fraction(count, factorial(2*ell+2**p-1))
        # Integrate (1-2*b*c)^ell on the unit simplex in four colours.
        if p==1:
            _check(ratio == 1)
        if p==2:
            expected = sum(
                Fraction(comb(ell,j)*(-2)**j*factorial(j)**2, factorial(2*j+3))
                for j in range(ell+1))
            _check(ratio == expected)
        values.append((count, ratio))
        if ell == bound:
            break
        nxt = Counter()
        for a, ca in power.items():
            for b, cb in base.items():
                nxt[tuple(i+j for i,j in zip(a,b))] += ca*cb
        power = nxt
    return values


def main():
    bounds = {1:12,2:12,3:6,4:3}
    sums = {p:polynomial_sums(p,k) for p,k in bounds.items()}
    results = []
    for ell in range(13):
        row = {'ell':ell}
        if ell<=3:
            histogram = Counter(direct_F(s) for s in permutations(range(2*ell)))
            _check(sum(histogram.values()) == factorial(2*ell))
            row['permutations'] = sum(histogram.values())
            row['F_histogram'] = dict(sorted(histogram.items()))
        for p in bounds:
            if ell>bounds[p]:
                continue
            count, ratio = sums[p][ell]
            if ell<=3:
                _check(sum(f**p * n for f,n in histogram.items()) == count)
            row['sum_F_power_'+str(p)] = count
            row['normalised_'+str(p)] = str(ratio)
        results.append(row)
    print(json.dumps({'status':'PASS','explicit_permutation_max_ell':3,
                      'polynomial_max_ell_by_p':bounds,
                      'normalisation':'divide by (2*ell + 2**p - 1)!',
                      'results':results}, indent=2))


if __name__=='__main__':
    main()
