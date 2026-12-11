"""Exhaustive finite check of comparator fixed points and simultaneous cycle switching."""
def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
from itertools import permutations, combinations
from collections import Counter
from fractions import Fraction as F
from math import factorial,comb
def update(vector,network):
    for i,j in network:
        if (vector>>i)&1 and not (vector>>j)&1:
            vector ^= (1<<i)|(1<<j)
    return vector
def cycles(mapping):
    seen=set()
    ans=[]
    for i in mapping:
        walk=[]
        j=i
        while j not in seen:
            seen.add(j)
            walk.append(j)
            j=mapping[j]
        if j in walk:
            ans.append(walk[walk.index(j):])
    return ans
def run(k,network):
    comps=list(range(k))
    for i,j in network:
        comps=[comps[i] if a==comps[j] else a for a in comps]
    allv=range(1<<k)
    output=[update(x,network) for x in allv]
    J=2;z=F(1,3)
    observed=Counter(); expected=Counter()
    allstates=switches=0
    for p in permutations(range(k)):
        b=[sum(1<<p[i] for i in range(k) if (out>>i)&1) for out in output]
        for x in allv:
            if b[x]!=x:continue
            allstates+=1
            r=x.bit_count()
            verts=[[i for i in range(k) if (x>>i)&1==q] for q in range(2)]
            fs=[{i:(x^b[x^(1<<i)]).bit_length()-1 for i in vs} for vs in verts]
            cs=[cycles(f) for f in fs]
            for q in range(2):
                observed[x,q]+=z**sum(len(c)<=J for c in cs[q])
            c=cs[0]+cs[1];boundary=len(cs[0])
            for mask in range(1<<len(c)):
                up={i for j in range(boundary) if mask>>j&1 for i in c[j]}
                down={i for j in range(boundary,len(c)) if mask>>j&1 for i in c[j]}
                if {comps[i] for i in up}&{comps[i] for i in down}: continue
                switches+=1
                y=x^sum(1<<i for i in up|down)
                _check(b[y]==y)
    _check(allstates==factorial(k)*(k+1))
    coeff=[F(1)]
    for j in range(1,k+1):
        coeff.append((z-1)*sum(coeff[j-i] for i in range(1,min(j,J)+1))/j)
    for x in allv:
        for q in range(2):
            sites=[i for i in range(k) if x>>i&1==q]
            s=len(sites)
            g={i:(output[x]^output[x^(1<<i)]).bit_length()-1 for i in sites}
            p=[F(sum(len({g[i] for i in t})==j for t in combinations(sites,j)),comb(s,j)) for j in range(s+1)]
            expected[x,q]=factorial(s)*factorial(k-s)*sum(p[j]*coeff[j] for j in range(s+1))
    _check(observed==expected)
    print('wires',k,'network',network,'fixed points',allstates,'legal signed unions',switches)
for network in (((0,1),(2,3),(4,5)),((0,1),(1,2),(4,3),(5,3)),((0,1),(3,1),(1,2),(4,1),(1,5)),((4,3),(2,3),(3,0),(1,0),(0,5))):run(6,network)
