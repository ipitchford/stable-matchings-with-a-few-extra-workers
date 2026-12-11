"""Monte Carlo check of the exact pair classes at n=4, d=1.

Usage:  python3 -B n4_classes.py [samples] [seed]      (defaults 30000000 and 4)

Compiles simulate.c into a temporary directory, runs
    simulate 4 1 SAMPLES SEED 1
(the final argument switches on pair-class output), and averages, over the
sampled markets, the number T_{a,b} of ordered pairs (M, M') of stable matchings
in which a firms strictly prefer M and b firms strictly prefer M'.
The exact values are read from ../structure/finite.json. The script prints a JSON
record with the command, seed, sample count, the estimates with standard errors
and their distance from the exact values in standard errors; it exits non-zero
if any class is more than five standard errors away. Output is deterministic for
a given seed on a given platform."""
import json, math, shutil, subprocess, sys, tempfile
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main(samples, seed):
    exact = next(r['T'] for r in json.loads((HERE.parent / 'structure' / 'finite.json').read_text())
                 if r['n'] == 4 and r['d'] == 1)
    tmp = Path(tempfile.mkdtemp(prefix='matching-n4-'))
    try:
        subprocess.run(['cc', '-O2', '-o', str(tmp / 'simulate'), str(HERE / 'simulate.c'), '-lm'], check=True)
        cmd = ['simulate', '4', '1', str(samples), str(seed), '1']
        s1 = defaultdict(int); s2 = defaultdict(int); count = 0
        with subprocess.Popen([str(tmp / 'simulate')] + cmd[1:], stdout=subprocess.PIPE, text=True) as p:
            for line in p.stdout:
                count += 1
                for tok in line.split()[3:]:
                    key, v = tok.split(':'); v = int(v)
                    s1[key] += v; s2[key] += v * v
        if p.returncode != 0:
            raise RuntimeError('simulate failed')
    finally:
        shutil.rmtree(tmp)
    if count != samples:
        raise RuntimeError(f'expected {samples} samples, read {count}')
    rows = {}; worst = 0.0
    for key in sorted(set(exact) | set(s1)):
        mean = s1[key] / count
        se = math.sqrt(max(s2[key] / count - mean * mean, 0.0) / count)
        want = float(Fraction(exact.get(key, '0')))
        z = abs(mean - want) / se if se > 0 else (0.0 if mean == want else math.inf)
        worst = max(worst, z)
        rows[key] = {'estimate': round(mean, 9), 'se': float(f'{se:.3g}'),
                     'exact': exact.get(key, '0'), 'z': round(z, 3)}
    out = {'command': ' '.join(cmd), 'samples': count, 'seed': seed, 'classes': rows,
           'max_z': round(worst, 3), 'pass': worst < 5}
    print(json.dumps(out, indent=1))
    return 0 if worst < 5 else 1


if __name__ == '__main__':
    a = sys.argv[1:]
    sys.exit(main(int(a[0]) if a else 30000000, int(a[1]) if len(a) > 1 else 4))
