def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
from itertools import product,permutations,accumulate
from collections import Counter
from math import factorial as fac,prod
from fractions import Fraction
from functools import lru_cache
import json

@lru_cache(None)
def coefficient_integral(f,w,d):
    """Score variables are best costs and positive gaps; final slack integrates
    over each firm's unused candidates with power d. Worker paths reversed."""
    n=len(f); r=len(f[0][0])+1
    props=[(0,)+q[0] for q in f+w]
    rank=tuple(accumulate((0,)+tuple(map(len,props))))
    P=Counter({(0,)*rank[-1]:1})
    for i,(_,partners) in enumerate(f):
        for j in range(n):
            if j in partners: continue
            # Expand 1-u_i*v_j+sum_{J subset I}p_iI q_jJ on an unused cell.
            forbidden=[(rank[i]+a,rank[n+j]+b) for a,I in enumerate(props[i]) for b,J in enumerate(props[n+j]) if (not a) or (not b) or J&I!=J]
            Q=P.copy()
            for terms,c in P.items():
                for a,b in forbidden:
                    ex=list(terms);ex[a]+=1;ex[b]+=1
                    Q[tuple(ex)]-=c
            P=Q
    ans=Fraction()
    for term,c in P.items():
        num=c*prod(fac(t) for t in term)*fac(d)**n
        den=prod(fac((d if i<n else 0)+len(props[i])+sum(term[rank[i]:rank[i+1]])) for i in range(2*n))
        ans+=Fraction(num,den)
    return ans

def compute(n,r,d):
    full=2**r-1
    perm=list(permutations(range(n)))
    events=Counter();mass=Fraction()
    for tail in product(perm,repeat=r-1):
        rows=list(zip(perm[0],*tail))
        for orders in product(*(permutations(set(row)) for row in rows)):
            worker=[[] for _ in range(n)]
            firms=[]
            for i,partner_seq in enumerate(orders):
                prev=0;cuts=[]
                for j in partner_seq:
                    nxt=prev+sum(1<<a for a,v in enumerate(rows[i]) if v==j)
                    worker[j].append((prev,nxt,i));prev=nxt
                    if prev!=full:cuts.append(prev)
                firms.append((tuple(cuts),partner_seq))
            ws=[]
            for seq in worker:
                seq.sort()
                if any(x[1]!=y[0] for x,y in zip(seq,seq[1:])) or seq[0][0] or seq[-1][1]!=full:break
                ws.append((tuple(a for a,b,i in seq[1:]),tuple(i for a,b,i in seq)))
            if len(ws)<n:continue
            events[max(map(len,orders))]+=1
            mass+=coefficient_integral(tuple(firms),tuple(ws),d)
    mass*=fac(n+d)//fac(d)
    print(n,r,d,dict(events),mass)
    if d:
        raw=json.load(open('audit.json'))
        data=next(j for j in raw['exhaustive'] if (j['n'],j['d'])==(n,d))
        target=Fraction(sum(t['S']**r*t['representatives'] for t in data['histogram']),data['representatives'])
        _check(mass==target, (mass,target))
    else:
        profiles=0
        for ff in product(perm,repeat=n-1):
            f=(perm[0],)+ff
            for w in product(perm,repeat=n):
                count=sum(all(f[i][j]>=f[i][m[i]] or w[j][i]>=w[j][m.index(j)] for i in range(n) for j in range(n)) for m in perm)
                profiles+=count**r
        target=Fraction(profiles,fac(n)**(2*n-1))
        _check(mass==target, (mass,target))

for d,r in product((0,1),(3,4)):
    compute(3,r,d)
