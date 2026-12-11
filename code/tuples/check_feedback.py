"""Exact ordinal test for the feedback lemma. No random rankings or sampling.
For 2 to 5 moved labels, all derangements and all legal forests of 0, 1, 2
arrows, including all local preference orders. Compare all stable injections
with the assignments expected from fixed input bits, and test the factor 2^K.
Only best, worst and middle partners need to be listed. Unlisted partners
are less preferred than every listed partner on each list.
"""
def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
from itertools import product, permutations, combinations
from collections import Counter
for n in range(2,6):
    labels=tuple(range(n))
    candidates=list(permutations(labels))
    total=Counter()
    for endpoint in candidates:
        if any(endpoint[i]==i for i in labels): continue
        potential=[(i,j) for i in labels for j in labels if j!=i and j!=endpoint[i]]
        for size in range(3):
            for arrows in combinations(potential,size):
                if len(set(map(frozenset,arrows)))<size: continue
                # K: number of cycles using no marked labels
                marked={z for pair in arrows for z in pair}
                remaining=set(labels); K=0
                while remaining:
                    cycle=set()
                    z=min(remaining)
                    while z not in cycle:
                        cycle.add(z); remaining.remove(z); z=endpoint[z]
                    K+=int(not cycle.intersection(marked))
                for ordered in permutations(arrows):
                    if size==2:
                        (a,b),(c,d)=ordered
                        if a==d: continue # incoming must precede outgoing
                        if len({a,b,c,d})==4 and a>c: continue # independent
                    F=[[i]+[b for a,b in ordered if a==i]+[endpoint[i]] for i in labels]
                    W=[[endpoint.index(j)]+[a for a,b in ordered if b==j]+[j] for j in labels]
                    stable=set()
                    for M in candidates:
                        if any(M[i] not in F[i] for i in labels): continue
                        if all(W[j].index(M.index(j))<W[j].index(i)
                            for i in labels for j in F[i][:F[i].index(M[i])]):
                            stable.add(M)
                    via_bits=set()
                    proj=set()
                    for x in product([0,1],repeat=n):
                        y=list(x); M=list(labels)
                        for i,j in ordered:
                            if y[i]>y[j]:
                                y[i],y[j]=0,1; M[i]=j
                        if any(y[i]!=x[endpoint[i]] for i in labels):continue
                        for i in labels:
                            if y[i]:M[i]=endpoint[i]
                        via_bits.add(tuple(M))
                        proj.add(tuple(x[i] for i in sorted(marked)))
                    _check(via_bits==stable and len(stable)==len(proj)*2**K)
                    total[size]+=1
    print('moved',n,'instances by arrow count',dict(total),'all',sum(total.values()))
