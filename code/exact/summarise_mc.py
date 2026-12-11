"""Summarise the simulated markets in mc/ (Table of simulations in the paper).
Each line of mc/big_n_d.txt is: S D two_partner_firms. Illustration only, not proof."""
import math, statistics, sys
from pathlib import Path
here = Path(__file__).resolve().parent
rows = []
for n, d in [(200, 1), (1000, 1), (4000, 1), (1000, 31), (4000, 63), (4000, 400)]:
    data = [line.split() for line in (here / 'mc' / f'big_{n}_{d}.txt').read_text().splitlines()]
    S = [int(r[0]) for r in data]; D = [int(r[1]) for r in data]
    L = math.log(1 + n / d); N = n / (d * L); rho = 1 - 1 / N
    mu = sum(S) / len(S)
    logs = [math.log(s) for s in S]
    rows.append(dict(n=n, d=d, samples=len(S), N=round(N, 1), pred=round(N * math.exp(-rho), 1),
                     mean=round(mu, 1), median=statistics.median(S),
                     mean_D_over_N=round(sum(D) / len(D) / N, 2),
                     P_D_gt_N=round(sum(x > N for x in D) / len(D), 2),
                     P_S_ge_mean=round(sum(s >= mu for s in S) / len(S), 2),
                     median_over_mean=round(statistics.median(S) / mu, 2),
                     var_log_S=round(statistics.pvariance(logs), 2)))
for r in rows:
    print(' '.join(f'{k}={v}' for k, v in r.items()))
