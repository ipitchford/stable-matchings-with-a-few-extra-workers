#!/usr/bin/env python3
"""Deterministic finite checks for stable lattice widths.

Python 3.10+. Pure integer arithmetic. Run with python3 identity.py > identity.json

For n=2,3 enumerate the full preference law via exchangeable labels and
bit sets. Find all stable injections directly by testing blocking pairs.
Group worker profiles for a fixed firm profile by their entire stable set.
Extract the cover relation directly from componentwise rank domination.
Verify the two-variable polynomial identity from independent firm freezes
and rank cutoffs on each such family. Here V and W are measured in firm
partners changed and total rank increase from the firm-optimal assignment.
For n=4 add a restricted family allowing simultaneous disjoint cycles.
The polynomial check is formal integer coefficient comparison. It tests
only the displayed finite sizes, not the limit theorems.
"""
def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
from collections import Counter
from fractions import Fraction
from itertools import permutations, product
from math import factorial
import json


def family_check(members, f, extra=None):
    ranks = [tuple(row[w] for row, w in zip(f, a)) for a in members]
    bottom = tuple(map(min, zip(*ranks)))
    top = tuple(map(max, zip(*ranks)))
    _check(bottom in ranks and top in ranks)
    def point(a):
        return (sum(x != y for x,y in zip(a,bottom)), sum(a)-sum(bottom))
    def above(a,b):
        return a != b and all(x>=y for x,y in zip(a,b))
    result = Counter()
    for r in ranks:
        v, w = point(r)
        polynomial = Counter({(v,w):1})
        larger = [a for a in ranks if above(a,r)]
        used = set()
        for c in larger:
            if any(above(c,b) for b in larger):
                continue
            changed = {i for i in range(len(c)) if c[i] != r[i]}
            _check(len(changed)>=2 and changed.isdisjoint(used))
            used.update(changed)
            u, z = point(c)
            for (i,j), count in list(polynomial.items()):
                polynomial[i+u-v,j+z-w] -= count
        if extra is not None:
            extra[len([c for c in larger if not any(above(c,b) for b in larger)])]+=1
        result.update(polynomial)
    _check(result == Counter({(0,0):1}))
    return point(top)


def check(n,d):
    m=n+d
    m_perm = list(permutations(range(m)))
    n_perm = list(permutations(range(n)))
    size = len(n_perm)**m
    full=(1<<size)-1
    # Digit j in the profile index is the ranking of worker j.
    block = {}
    for j,old,suitor in product(range(m),range(-1,n),range(n)):
        stride = len(n_perm)**j
        base = (1<<stride)-1
        row = sum(base<<(k*stride) for k,order in enumerate(n_perm)
                  if old==-1 or order[suitor]<order[old])
        block[j,old,suitor] = full//((1<<(stride*len(n_perm)))-1)*row
    tests={}
    for a in permutations(range(m),n):
        tests[a]=[(i,j,block[j,a.index(j) if j in a else -1,i])
                  for i,j in product(range(n),range(m)) if a[i]!=j]
    hist=Counter()
    groups=0
    for other in product(m_perm,repeat=n-1):
        # Use a worker relabelling to fix the first firm's rank vector.
        f=(m_perm[0],)+other
        partition=[(full,())]
        for a, pairs in tests.items():
            bits=full
            for i,j,veto in pairs:
                if f[i][j]<f[i][a[i]]:
                    bits &= ~veto
                    if not bits:
                        break
            if not bits:
                continue
            updated=[]
            for rows, family in partition:
                yes=rows & bits
                no=rows ^ yes
                if yes:
                    updated.append((yes,family+(a,)))
                if no:
                    updated.append((no,family))
            partition=updated
        for rows,family in partition:
            _check(family)
            groups+=1
            v,w=family_check(family,f)
            hist[len(family),v,w]+=rows.bit_count()
    total=sum(hist.values())
    _check(total==size*len(m_perm)**(n-1))
    return dict(n=n,d=d,profile_classes_checked=groups,
                full_profiles_represented=total*factorial(m),
                profiles_after_relabelling=total,
                EV=str(Fraction(sum(v*x for (_,v,w),x in hist.items()),total)),
                EW=str(Fraction(sum(w*x for (_,v,w),x in hist.items()),total)),
                probability_unique=str(Fraction(hist[1,0,0],total)),
                polynomial_identity='PASS',
                counts_by_S_V_W=[[a,v,w,x] for (a,v,w),x in sorted(hist.items())])


def ring_four():
    """Two potentially improving neighbours per worker and one surplus worker.

    Every firm lists its own worker first, then the opposite worker,
    then its two neighbours and the surplus worker in any order.
    Workers rank both neighbours above their original partner, allowing
    either order, and place the opposite firm last. The extra worker never
    matches. Her 24 rankings are all equivalent.
    """
    n=4
    def vectors(i):
        return [(i-1)%4,(i+1)%4]
    def rank(order):
        return [order.index(j) for j in range(len(order))]
    rows=[[rank([i,(i+2)%4]+list(p)) for p in permutations(vectors(i)+[4])]
          for i in range(n)]
    cols=[[rank(list(p)+[i,(i+2)%4]) for p in permutations(vectors(i))]
          for i in range(n)]
    # The identity is stable by construction. Only workers 0..3 can match.
    assignments=[a for a in permutations(range(n)) if all(
        a[i]!=(i+2)%4 for i in range(n))]
    stats=Counter()
    groups=0
    for f in product(*rows):
        allowed=[a for a in assignments if all(
            f[i][a[i]]<f[i][4] for i in range(n))]
        for g in product(*cols):
            family=[]
            for a in allowed:
                if all(f[i][a[i]]<=f[i][j] or g[j][a.index(j)]<g[j][i]
                       for i,j in product(range(n),repeat=2)):
                    family.append(a)
            family_check(family,f,stats)
            groups+=1
    _check(stats[2]>0)
    return dict(n=4,d=1,restricted_family='cycle graph with inert opposite pair',
                restricted_profiles=groups,stable_states_by_number_of_covers=dict(stats),
                polynomial_identity='PASS')


if __name__=='__main__':
    print(json.dumps([check(*args) for args in ((2,1),(2,2),(2,3),(3,1),(3,2))]
                     +[ring_four()],indent=2))
