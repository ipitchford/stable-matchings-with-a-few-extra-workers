"""Check the three-firm example: exactly three stable matchings abc, bac, cab,
whatever worker s's ranking. Exits non-zero on failure (no assert)."""
import itertools, sys
F = {"A": "abcs", "B": "basc", "C": "cbsa"}
base = {"a": "BAC", "b": "CAB", "c": "ACB"}
def stable(m, Wp):
    for f, pf in F.items():
        for w in pf:
            if w == m[f]:
                continue
            if pf.index(w) < pf.index(m[f]):
                cur = [g for g in m if m[g] == w]
                if not cur or Wp[w].index(f) < Wp[w].index(cur[0]):
                    return False
    return True
ok = True
for sp in itertools.permutations("ABC"):
    Wp = dict(base, s="".join(sp))
    found = sorted("".join(m) for m in itertools.permutations("abcs", 3)
                   if stable(dict(zip("ABC", m)), Wp))
    print("".join(sp), found)
    ok &= found == ["abc", "bac", "cab"]
print("PASS" if ok else "FAIL"); sys.exit(0 if ok else 1)
