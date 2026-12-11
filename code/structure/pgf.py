#!/usr/bin/env python3
"""Exact polynomial check of the successor-determinant identity.

Use Python 3.10+ and only the standard library. Run 'python3 pgf.py > pgf.json'.
Each row starts with its own worker, then a uniform permutation of all other
workers and d always-willing sinks. A matched worker j assigns its initial
partner the fixed threshold y_j, and other firms independent U[0,1] scores,
lower being better. No simulation or floating point arithmetic is used.

For each possible stable matching J, sum over full prefixes of firm orders
through the partners in J. Evaluate the determinant by permutation expansion.
A selected edge contributes an acceptance factor s_j, and every earlier
eligible worker contributes 1-s_h, at the *current* thresholds. Integrate
these monomials over the new partner scores. Keep the full polynomial in
u (newly moved firms) and z (firm rank increments) as a sparse dictionary.
In addition to rational evaluations, retain the powers of every initial y_j
and check exact cancellation coefficient by coefficient in all variables.
Two intentionally incorrect variants test sensitivity to dropped sinks and
to counting only willing alternatives when measuring the next jump.
"""
def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
from fractions import Fraction as Q
from itertools import permutations, product
from collections import Counter, defaultdict
from math import factorial as fac, comb, prod
from functools import lru_cache
import json


@lru_cache(None)
def moment(moved,y,a,b):
    if not moved:
        return y**a*(1-y)**b
    # Integrate s^a (1-s)^b ds from 0 to y. No division by y.
    # Lebesgue measure already accounts for accepting the incoming firm.
    return sum((-1)**k*comb(b,k)*y**(a+k+1)/(a+k+1) for k in range(b+1))


@lru_cache(None)
def symbolic_moment(moved,a,b):
    # Entries are (power of y, coefficient) before substituting any number.
    # For a fixed worker the threshold is y itself. A changed threshold is
    # integrated, increasing the exponent and dividing by the new exponent.
    return tuple((a+k+int(moved),
                  Q((-1)**k*comb(b,k),a+k+1 if moved else 1))
                 for k in range(b+1))


def prefixes(n,i,target):
    if target==i:
        return [()]
    alternatives=tuple(j for j in range(n) if j not in (i,target))
    # An unmatched worker anywhere before the target would block J.
    return [before+(target,) for r in range(len(alternatives)+1)
            for before in permutations(alternatives,r)]


@lru_cache(None)
def edge_terms(n,d,i,target,prefix):
    """Probability terms of one non-sink successor, before integrating scores.

    Each triple records gap, failed workers and multiplicity/order count.
    Sinks retain distinct labels in the order enumeration.
    """
    available=tuple(j for j in range(n+d) if j!=i and j not in prefix)
    if target not in available:
        return ()
    counts=Counter()
    for order in permutations(available):
        gap=1+order.index(target)
        before=order[:gap-1]
        if any(j>=n for j in before):
            continue
        counts[gap,tuple(sorted(before))]+=1
    return tuple((g,b,Q(count,fac(len(available)))) for (g,b),count in counts.items())


def sign(sigma):
    return (-1)**sum(x>y for i,x in enumerate(sigma) for y in sigma[i+1:])


def export(poly):
    return {f'{u},{z}':str(c) for (u,z),c in sorted(poly.items()) if c}


def check(y,d):
    n=len(y)
    labels=tuple(range(n))
    bijections=list(permutations(labels))
    score=defaultdict(Q)
    unit=defaultdict(Q)
    no_sink=defaultdict(Q)
    positive=defaultdict(Q)
    grouped=defaultdict(Q)
    prefix_count=0
    for J in bijections:
        # Worker labels retain initial firm names. A worker receives a
        # new owner iff J[j] != j, though its new owner is J^{-1}(j).
        moved=tuple(i!=J[i] for i in labels)
        for rows in product(*(prefixes(n,i,J[i]) for i in labels)):
            prefix_count+=1
            V=sum(moved)
            W=sum(map(len,rows))
            normal=prod(Q(fac(n+d-1-len(row)),fac(n+d-1)) for row in rows)
            failures=Counter(j for row in rows for j in row[:-1])
            # The initial partners on changed rows cannot block, because
            # the changed workers are integrated only up to y_j. The other
            # workers preceding a new partner must strictly reject that row.
            for sigma in bijections:
                active=[i for i in labels if sigma[i]!=i]
                parity=sign(sigma)*(-1)**len(active)
                # A directed edge i -> h targets current worker J[h].
                targets=[J[sigma[i]] for i in active]
                u_exp=V+sum(not moved[i] for i in active)
                for sinks in (d,0):
                    factors=[edge_terms(n,sinks,i,j,rows[i])
                             for i,j in zip(active,targets)]
                    for terms in product(*factors):
                        exponent=W+sum(gap for gap,_,_ in terms)
                        cnt=failures.copy()
                        for _,before,_ in terms:
                            cnt.update(before)
                        mass=parity*normal*prod(c for _,_,c in terms)
                        if sinks==d:
                            args=tuple((moved[j],int(j in targets),cnt[j]) for j in labels)
                            grouped[u_exp,exponent,args]+=mass
                        mass*=prod(moment(moved[j],y[j],int(j in targets),cnt[j])
                                   for j in labels)
                        if sinks==d:
                            score[u_exp,exponent]+=mass
                            unit[u_exp,W+len(terms)]+=mass
                            if not active:
                                positive[V,W]+=mass
                        else:
                            no_sink[u_exp,exponent]+=mass
    coefficients=defaultdict(Q)
    for (ue,ze,args),weight in grouped.items():
        if weight:
            for term in product(*(symbolic_moment(*a) for a in args)):
                powers=tuple(j for j,_ in term)
                coefficients[(ue,ze)+powers]+=weight*prod(v for _,v in term)
    nonzero={k:v for k,v in coefficients.items() if v}
    _check(nonzero=={(0,)*(n+2):Q(1)})
    _check(export(score)=={'0,0':'1'})
    _check(export(no_sink)!={'0,0':'1'})
    # At n=2 only a single other matched worker is available. If it is
    # first willing it is in rank position one, so the mutation is silent.
    _check((export(unit)=={'0,0':'1'})==(n==2))
    if n>=3:
        _check(any(z>u and c>0 for (u,z),c in positive.items()))
    return {'n':n,'d':d,'initial_thresholds':list(map(str,y)),
            'prefix_configurations':prefix_count,
            'monomials_checked_in_u_z_and_all_thresholds':len(coefficients),
            'symbolic_nonzero_terms':{','.join(map(str,k)):str(v)
                                      for k,v in nonzero.items()},
            'expected_stable_count':str(sum(positive.values())),
            'stable_terms_before_cancellation':export(positive),
            'correct_polynomial':export(score),
            'wrong_unit_gap_polynomial':export(unit),
            'wrong_sinks_removed_from_suffix_polynomial':export(no_sink)}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    cases=[(n,d) for n in (2,3) for d in (1,2,3)]+[(4,1)]
    thresholds=[Q(1,2),Q(2,3),Q(3,5),Q(5,7)]
    print(json.dumps([check(tuple(thresholds[:n]),d) for n,d in cases],indent=2))
