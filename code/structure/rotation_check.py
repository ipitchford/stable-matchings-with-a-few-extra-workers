#!/usr/bin/env python3
"""Exhaustive finite checks for exposed rotations above a stable base.

Python 3.10+ standard library. Run python3 rotation_check.py > rotation_check.json.
The optional --full-four includes the more expensive unrestricted n=4 case.

Name each matched worker by its original firm. A row lists workers willing to
take that firm over their initial partner, in the firm's order after its
initial worker, stopping before its first unmatched worker. A column ranks
its incoming firms, all above its initial firm. Every such ordered digraph
is realised by complete lists: put the original worker first in each row,
then the arcs, then one unmatched worker, then the rest. Put the incoming
firms in the specified column order before each matched worker's initial
partner and append the rest. More unmatched workers can go last.

We test intervals above this base, not the number of full profiles producing
each digraph. Irrelevant pairs omitted by this representation cannot affect
stability above the base. The program accepts a matching solely by checking
its edges and all possible blocking pairs, independently of the rotation
rule. It does not simulate a probability law or prove an asymptotic result.
"""
def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
import argparse
import json
from itertools import combinations, permutations, product
from collections import Counter
from math import factorial, prod


def subsets(seq, limit):
    for k in range(limit+1):
        yield from combinations(seq,k)


def cycles(next_firm):
    """List each directed cycle once, starting at its least element."""
    out=[]
    for i in range(len(next_firm)):
        path=[i]
        j=next_firm[i]
        while j is not None and j>i and j not in path:
            path.append(j)
            j=next_firm[j]
        if j==i:
            out.append(tuple(path))
    return out


def trial(rows,cols,feasible,stats):
    n=len(rows)
    agents=range(n)
    f=[{j:t for t,j in enumerate((i,)+row)} for i,row in enumerate(rows)]
    w=[{i:t for t,i in enumerate(col+(j,))} for j,col in enumerate(cols)]
    base=tuple(agents)

    def owners(m):
        return tuple(m.index(j) for j in agents)

    def stable(m):
        inv=owners(m)
        return all(w[j][inv[j]] < w[j][i]
                   for i in agents for j in rows[i][:max(f[i][m[i]]-1,0)])

    family={m for m in feasible if stable(m)}
    _check(base in family)

    def upper(m,nu):
        # Is m weakly worker-better (firm-worse) than nu?
        return all(f[i][m[i]]>=f[i][nu[i]] for i in agents)

    def best(subfamily):
        top=tuple(max((m[i] for m in subfamily),key=f[i].get) for i in agents)
        _check(top in subfamily)
        return top

    def exposed(m):
        owner=owners(m)
        succ=[]
        for i in agents:
            j=next((j for j in rows[i][f[i][m[i]]:]
                    if w[j][i]<w[j][owner[j]]),None)
            succ.append(None if j is None else owner[j])
        return cycles(succ)

    def rotate(m,cyc):
        out=list(m)
        for i,h in zip(cyc,cyc[1:]+cyc[:1]):
            out[i]=m[h]
        return tuple(out)

    stats['instances']+=1
    stats['stable_matchings']+=len(family)
    initial=exposed(base)
    stats[f'instances_with_{len(initial)}_initial_cycles']+=1
    _check(len(family)>=2**len(initial))
    for subset in subsets(initial,len(initial)):
        m=base
        for cyc in subset:
            m=rotate(m,cyc)
        _check(m in family)

    for m in family:
        above={nu for nu in family if upper(nu,m)}
        ex=exposed(m)
        # Check that the successor cycles give all and only immediate covers.
        covers={nu for nu in above-{m}
                if not any(upper(nu,z) for z in above-{m,nu})}
        _check(covers=={rotate(m,c) for c in ex})
        # For every nonempty frozen set, its greatest compatible point has
        # an exposed cycle exactly when there exists an unfrozen alternative.
        for fixed in subsets(tuple(agents),n):
            if not fixed:
                continue
            frozen={nu for nu in above if all(nu[i]==m[i] for i in fixed)}
            maximal=best(frozen)
            possible=exposed(maximal)
            _check(bool(possible)==(frozen!=above))
            _check(all(set(c).intersection(fixed) for c in possible))
            stats['frozen_criteria']+=1

        for c in ex:
            stats['exposed_cycle_tests']+=1
            r=rotate(m,c)
            # Pre-rotation fibre and post-rotation interval.
            pre={nu for nu in above if all(nu[i]==m[i] for i in c)}
            post={nu for nu in above if upper(nu,r)}
            _check(pre.isdisjoint(post) and pre|post==above)
            _check(all(all(nu[i]!=m[i] for i in c) for nu in post))
            fixed_post={nu for nu in post if all(nu[i]==r[i] for i in c)}
            image={rotate(nu,c) for nu in pre}
            _check(image<=fixed_post)
            top=best(fixed_post)
            old_owner,new_owner=owners(m),owners(r)
            marked_workers={m[i] for i in c}
            # Only the vetoes of marked workers weakened in the fixed fibre.
            veto=any(j in marked_workers and f[i][m[i]]<f[i][j]<f[i][top[i]]
                     and w[j][new_owner[j]]<w[j][i]<w[j][old_owner[j]]
                     for i in agents if i not in c for j in rows[i])
            _check((image==fixed_post)==(not veto))
            movable=bool(exposed(top))
            _check(movable==(post!=fixed_post))
            _check(len(above)>=2*len(pre))
            _check((len(above)==2*len(pre))==(not movable and not veto))
            stats['veto_yes' if veto else 'veto_no']+=1
            stats['post_movable' if movable else 'post_fixed']+=1
            stats['double_exact' if len(above)==2*len(pre) else 'double_strict']+=1


def run(n,limit):
    stats=Counter()
    vertices=tuple(range(n))
    options=[list(subsets(tuple(j for j in vertices if j!=i),limit)) for i in vertices]
    all_assignments=list(permutations(vertices))
    expected=0
    for edges in product(*options):
        incoming=[tuple(i for i in vertices if j in edges[i]) for j in vertices]
        if any(len(v)>limit for v in incoming):
            continue
        expected+=prod(factorial(len(z)) for z in edges+tuple(incoming))
        feasible=[m for m in all_assignments if all(i==j or j in edges[i]
                                                      for i,j in enumerate(m))]
        for rows in product(*(permutations(z) for z in edges)):
            for cols in product(*(permutations(z) for z in incoming)):
                trial(rows,cols,feasible,stats)
    _check(expected==stats['instances'])
    return {'n':n,'max_in_and_out_degree':limit,**dict(sorted(stats.items()))}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    parser=argparse.ArgumentParser()
    parser.add_argument('--full-four',action='store_true')
    args=parser.parse_args()
    cases=[(1,0),(2,1),(3,2),(4,3 if args.full_four else 2)]
    results=[run(n,l) for n,l in cases]
    _check(results[-1]['instances_with_2_initial_cycles']>0)
    _check(all(results[-1][name]>0 for name in ['veto_yes','post_movable','double_exact']))
    print(json.dumps(results,indent=2))
