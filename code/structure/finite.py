#!/usr/bin/env python3
"""Exact finite checks for stable injections. Python 3.10+, standard library.

No randomness. All entries of T count ordered stable pairs in expectation,
including the diagonal. The direct method visits preference profiles (the
workers' lists in parallel as bits), using the first firm's list to name
workers. The second method enumerates rankings for a fixed reference pair.
The third integrates the split score polynomial. No source code from the
preceding papers was used.

Run 'python3 finite.py' to reproduce the default JSON on stdout.
"""
def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
import json
from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import permutations, product
from math import factorial as fac, prod


def direct(n, d):
    """All injections, all preferences, fixing only the names of workers."""
    m = n+d
    assignments = list(permutations(range(m), n))
    # A rank vector is indexed by alternative, with zero best.
    orders = list(permutations(range(n)))
    f_orders = list(permutations(range(m)))
    profiles = len(orders)**m
    full = (1 << profiles)-1
    # Bit i identifies one complete worker profile, encoded in base n!.
    accepts = {}
    for j, incumbent, suitor in product(range(m), range(-1, n), range(n)):
        block = len(orders)**j
        tile = sum(((1 << block)-1) << (k*block)
                   for k, order in enumerate(orders)
                   if incumbent == -1 or order[suitor] < order[incumbent])
        accepts[j, incumbent, suitor] = full//((1 << (block*len(orders)))-1)*tile
    contenders = []
    for mu in assignments:
        owners = [-1]*m
        for i, j in enumerate(mu):
            owners[j] = i
        contenders.append([(i, j, accepts[j, owners[j], i])
                           for i in range(n) for j in range(m) if mu[i] != j])
    counts = Counter()
    singles = 0
    for tail in product(f_orders, repeat=n-1):
        f = (f_orders[0],)+tail
        survive = []
        for mu, tests in zip(assignments, contenders):
            good = full
            for i, j, wants in tests:
                if f[i][j] < f[i][mu[i]]:
                    good &= ~wants
                    if not good:
                        break
            if good:
                survive.append((mu,good))
                singles += good.bit_count()
        for mu, left in survive:
            for nu, right in survive:
                both = (left & right).bit_count()
                if both:
                    _check(set(mu) == set(nu))
                    a = sum(f[i][mu[i]] < f[i][nu[i]] for i in range(n))
                    b = sum(f[i][mu[i]] > f[i][nu[i]] for i in range(n))
                    counts[a,b] += both
    den = profiles * fac(m)**(n-1)
    _check(counts[0,0] == singles)
    return {k: Q(v,den) for k,v in counts.items()}


def permutations_by_shape(n):
    """Collapse conjugate permutations only, recording the exact multiplicity."""
    grouped = {}
    for sigma in permutations(range(n)):
        seen = set()
        cycles = []
        for j in range(n):
            if j not in seen:
                cyc = []
                while j not in seen:
                    seen.add(j)
                    cyc.append(j)
                    j = sigma[j]
                if len(cyc)>1:
                    cycles.append(cyc)
        shape = tuple(sorted(map(len, cycles)))
        if shape not in grouped:
            grouped[shape] = [sigma, cycles, 0]
        grouped[shape][2] += 1
    return grouped.values()


def rank_count(n, d):
    """Fixed first matching. Enumerate complete firm lists in compressed form.

    A list gives one restriction to each worker's ordering for each matching
    in which the firm wants to deviate. Bit operations count worker orders
    satisfying these restrictions. No cycle orientation lemma is used.
    """
    fs = list(permutations(range(n+d)))
    ws = list(permutations(range(n)))
    full = (1 << len(ws))-1
    masks = {(k,i):sum(1 << r for r,w in enumerate(ws) if w[k] < w[i])
             for k in range(n) for i in range(n)}
    classes = Counter()
    for sigma, _, mult in permutations_by_shape(n):
        second = [sigma.index(j) for j in range(n)]
        rows = []
        for i,h in enumerate(sigma):
            groups = Counter()
            for f in fs:
                if any(f[j]<max(f[i], f[h]) for j in range(n,n+d)):
                    continue
                allowed = [full]*n
                for j in range(n):
                    if f[j] < f[i]:
                        allowed[j] &= masks[j,i]
                    if f[j] < f[h]:
                        allowed[j] &= masks[second[j],i]
                groups[(int(f[i]<f[h]),tuple(allowed))] += 1
            rows.append([(a,p,w) for (a,p),w in groups.items()])
        moved = sum(i != h for i,h in enumerate(sigma))
        for choices in product(*rows):
            w = prod(e[2] for e in choices)
            for j in range(n):
                possible = full
                for _,p,_ in choices:
                    possible &= p[j]
                w *= possible.bit_count()
                if not w:
                    break
            if w:
                a = sum(e[0] for e in choices)
                classes[a, moved-a] += mult*w
    denom = fac(n+d)**n*fac(n)**n
    return {k: Q(v*(fac(n+d)//fac(d)),denom) for k,v in classes.items()}


@lru_cache(None)
def integral(n, d, moved, k, ell):
    """(n+d)! times integral u^k p^ell (1-u)^d over 0<p<u<1.
    A fixed vertex omits p entirely. Columns call with d=0.
    """
    _check(moved or not ell)
    h = k+ell+int(moved)
    num = fac(n+d)*fac(h)*fac(d)
    den = (ell+1)*fac(h+d+1)
    _check(num % den == 0)
    return num//den


def score(n,d,sigma,labels):
    """One fixed permutation and orientation. Exact integral via tensor sums.

    A column index encodes k+(n+1)*ell. For every eligible edge the
    possibilities are 1, -uv, and (equal nonzero type only) +pq.
    Multiply by integer-scaled beta integrals and normalise only at the end.
    """
    radix=n+1
    chunks=2*radix.bit_length()
    digit=(1 << chunks)-1
    dp = {0:1}
    for i,h in enumerate(sigma):
        opts = []
        for j in range(n):
            if j in (i,h):
                op = (0,)
            elif labels[i] and labels[i]==labels[j]:
                op = (0,1,radix)
            else:
                op = (0,1)
            opts.append(op)
        row_terms = []
        for v in product(*opts):
            k,ell = v.count(1),v.count(radix)
            weight = (-1)**k * integral(n,d,bool(labels[i]),k,ell)
            key = sum(val << (chunks*j) for j,val in enumerate(v))
            row_terms.append((key,weight))
        next_dp = defaultdict(int)
        for key, w in dp.items():
            for delta, coeff in row_terms:
                next_dp[key+delta] += w*coeff
        dp=next_dp
    total=0
    for key,w in dp.items():
        for j in range(n):
            ell,k = divmod(key & digit,radix)
            key >>= chunks
            w *= integral(n,0,bool(labels[j]),k,ell)
        total += w
    return Q(total, (fac(n+d)*fac(n))**n)


def split(n,d):
    classes=Counter()
    for sigma,cycles,mult in permutations_by_shape(n):
        for signs in product((-1,1),repeat=len(cycles)):
            labels=[0]*n
            for sign,cycle in zip(signs,cycles):
                for j in cycle:
                    labels[j]=sign
            a,b = labels.count(1),labels.count(-1)
            p=score(n,d,sigma,labels)
            _check(p>0)
            if (n,d)==(4,1) and len(cycles)==2:
                _check(p == (Q(674041,268738560000) if a==2 else
                             Q(98267569,17199267840000)))
            classes[a,b] += (fac(n+d)//fac(d))*mult*p
    _check(all(v==classes[b,a] for (a,b),v in classes.items()))
    return dict(classes)


# Cross-checks from Atashbar, version 1.3, section 9.
bench = {(2,1):Q(9,8), (3,1):Q(40657,31104), (2,2):Q(17,16),
         (2,3):Q(83,80), (3,2):Q(90007,77760),
         (4,1):Q(3652990993,2388787200), (5,1):Q(242866775489460553,136048896000000000)}


def run_case(n,d):
    classes=split(n,d)
    checked=['split']
    if n<=4:
        _check(rank_count(n,d)==classes, (n,d,'rank count'))
        checked.append('rank_count')
    if n<=3 and n+d<=5:
        _check(direct(n,d)==classes, (n,d,'direct'))
        checked.append('direct')
    second=sum(classes.values())
    first=classes[0,0]
    _check(second>=first**2>=1)
    if (n,d) in bench:
        _check(second==bench[n,d])
    if (n,d)==(5,1):
        _check(first==Q(28875460604909,23328000000000))
    return {'n':n,'d':d,'methods':checked,'E[S]':str(first),'E[S^2]':str(second),
            'T':{f'{a},{b}':str(v) for (a,b),v in sorted(classes.items())}}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    cases = [(n,d) for n in range(1,6) for d in range(1,4)]
    print(json.dumps([run_case(n,d) for n,d in cases], indent=2))
