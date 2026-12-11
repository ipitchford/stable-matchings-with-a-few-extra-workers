"""Optional larger exact score sums by symmetrising future equivalent columns.
Place beside finite.py. Run python3 extend.py > extend.json.
This uses the split integral, not direct rank or profile enumeration.
"""
def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
from finite import fac, integral, permutations_by_shape, split, Q, Counter, product, json
from functools import lru_cache
from collections import defaultdict


def contraction(n,d,sigma,labels):
    # Each column stores its two monomial degrees in one packed integer digit.
    radix=n+1
    chunks=2*radix.bit_length()
    digit=(1 << chunks)-1
    dp={0:1}
    rows=[]
    for i,h in enumerate(sigma):
        opts=[]
        for j in range(n):
            if j in (i,h):
                op=(0,)
            elif labels[i] and labels[i]==labels[j]:
                op=(0,1,radix)
            else:
                op=(0,1)
            opts.append(op)
        rows.append(opts)
    for i,opts in enumerate(rows):
        groups=defaultdict(list)
        done=[]
        # If a column has no incident edge among future rows, integrate it now.
        # Otherwise columns with equal column measures and identical remaining
        # choices in every future row can be permuted without changing the sum.
        for j in range(n):
            future=tuple(row[j] for row in rows[i+1:])
            if not any(len(o)>1 for o in future):
                done.append(j)
            else:
                groups[bool(labels[j]),future].append(j)
        # Build one lookup for each interchangeable block, caching only the
        # monomials encountered. All completed columns are evaluated separately.
        masks=[]
        done_masks=[]
        for group in groups.values():
            if len(group)>1:
                offsets=tuple(j*chunks for j in group)
                mask=sum(digit << offset for offset in offsets)
                masks.append((mask,offsets,{}))
        for j in done:
            if any(len(row[j])>1 for row in rows[:i+1]) and len(opts[j])>1:
                offset=j*chunks
                facs={}
                for k in range(n):
                    for ell in range(n-k-int(bool(labels[j]))):
                        if not ell or labels[j]:
                            facs[(radix*ell+k) << offset]=integral(n,0,bool(labels[j]),k,ell)
                done_masks.append((digit << offset,facs))
        keep=~sum(mask for mask,_ in done_masks)
        row_terms=[]
        for v in product(*opts):
            k,ell=v.count(1),v.count(radix)
            weight=(-1)**k*integral(n,d,bool(labels[i]),k,ell)
            key=sum(val << (chunks*j) for j,val in enumerate(v))
            row_terms.append((key,weight))
        raw=defaultdict(int)
        for key,w in dp.items():
            for delta,coeff in row_terms:
                raw[key+delta] += w*coeff
        new=defaultdict(int)
        for key,w in raw.items():
            for mask,facs in done_masks:
                w*=facs[key & mask]
            key &= keep
            for mask,offsets,cache in masks:
                sub=key & mask
                try:
                    change=cache[sub]
                except KeyError:
                    digits=sorted((sub >> o) & digit for o in offsets)
                    change=cache[sub]=sub ^ sum(v << o for v,o in zip(digits, offsets))
                key ^= change
            new[key] += w
        dp=new
    _check(list(dp)==[0])
    return Q(dp[0],(fac(n+d)*fac(n))**n)


def larger(n,d):
    _check(n>=3)  # each column has at least one edge
    out=Counter()
    for sigma,cycles,mult in permutations_by_shape(n):
        cache={}
        for signs in product((-1,1),repeat=len(cycles)):
            labels=[0]*n
            for sign,cycle in zip(signs,cycles):
                for j in cycle:
                    labels[j]=sign
            a,b=labels.count(1),labels.count(-1)
            # Whole cycles of the same length are interchangeable, as are
            # all signs simultaneously. Neither operation changes the integral.
            shape=tuple(sorted(tuple(sorted(len(c) for c,s in zip(cycles,signs) if s==sign))
                               for sign in (1,-1)))
            if shape not in cache:
                cache[shape]=contraction(n,d,sigma,labels)
            p=cache[shape]
            _check(p>0)
            out[a,b]+=p*mult*(fac(n+d)//fac(d))
    _check(all(v==out[b,a] for (a,b),v in out.items()))
    if n<=5:
        _check(out==split(n,d))
    return {'n':n,'d':d,'E[S]':str(out[0,0]),'E[S^2]':str(sum(out.values())),
            'T':{f'{a},{b}':str(v) for (a,b),v in sorted(out.items())}}


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('Assertions must be enabled.')
    print(json.dumps([larger(n,d) for n,d in [(3,1),(4,2),(5,1),(6,1)]],indent=2))
