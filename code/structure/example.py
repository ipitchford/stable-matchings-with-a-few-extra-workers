"""Complete-list example in Section 2. All six orders at s are tested."""
def _check(condition, message='check failed'):
    if not condition:
        raise RuntimeError(message)
from itertools import permutations
import json
rows=dict(A="abcs",B="basc",C="cbsa")
columns=dict(a="BAC",b="CAB",c="ACB")
seen=[]
for order in permutations('ABC'):
    columns['s']=''.join(order)
    stable=[]
    for assignment in permutations('abcs',3):
        M=dict(zip(rows,assignment))
        inv={j:i for i,j in M.items()}
        if any(j not in inv or columns[j].index(i)<columns[j].index(inv[j])
               for i in rows for j in rows[i][:rows[i].index(M[i])]):
            continue
        stable.append(''.join(assignment))
    _check(stable==['abc','bac','cab'])
    V=sum(i!=j for i,j in zip(stable[0],stable[-1]))
    W=sum(rows[i].index(j) for i,j in zip(rows,stable[-1]))
    Q=sum(columns[j].index(i)<columns[j].index(j.upper()) for i,b in zip(rows,stable[-1])
          for j in rows[i][1:rows[i].index(b)+1])
    _check((V,W,Q)==(3,4,4))
    seen.append(dict(s=columns['s'],stable=stable,V=V,W=W,Q=Q))
print(json.dumps(seen,indent=2))
