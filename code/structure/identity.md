# Finite checks for the two width variables

Run `python3 identity.py > identity.json` under Python 3.10 or newer. All polynomial coefficients and profile multiplicities are integers. The procedure shares the rank-vector and bit-set representation used in the small-profile check in `finite.py`. It computes different statistics.

For each preference profile the program finds the stable assignments by testing for blocking pairs. It then orders those assignments by their firm ranks. Write $V_J$ and $W_J$ for the number of changed firms and the total rank increase from the firm-optimal assignment to $J$. For each assignment $J$, write $K\succ J$ when $K$ covers $J$ in this order, so there is no assignment strictly between the two. The exact test is

$$
\sum_J u^{V_J}z^{W_J}
 \prod_{K\succ J}\left(1-u^{V_K-V_J}z^{W_K-W_J}\right)=1 .
$$

At a fixed assignment, the covers flip individual exposed cycles. This follows directly from the successor argument. Any higher assignment must change every firm on at least one exposed cycle, with their new ranks at least as large as the ranks reached by that flip. A single flip uses only first willing offers, so there is no intermediate assignment. The program also checks that different covers have disjoint changed sets. The formula counts the unique maximum after independent freezes and rank cuts. Conditional averaging over unrevealed suffixes gives the determinant in the paper. The code computes the covers directly. It does not need determinants or score integrals.

## Full profile spaces

| Firms | Surplus | Full profiles represented | Stable families checked with their firm ranks | Mean $V$ | Mean $W$ |
|---:|---:|---:|---:|---:|---:|
| 2 | 1 | 288 | 9 | 1/12 | 1/12 |
| 2 | 2 | 9,216 | 32 | 1/24 | 1/24 |
| 2 | 3 | 460,800 | 150 | 1/40 | 1/40 |
| 3 | 1 | 17,915,904 | 2,018 | 4247/20736 | 211/864 |
| 3 | 2 | 13,436,928,000 | 34,312 | 6871/64800 | 29/240 |

Each row uses worker relabelling to fix the first firm's order. The joint counts of $(S,V,W)$ in the JSON file use these reduced multiplicities. Grouping worker profiles that give an identical family for a fixed choice of firm ranks does not change any exponent in the polynomial. This is a deterministic enumeration, with no sampling.

## Restricted four-firm check

To exercise products involving multiple simultaneous flips, arrange four firms and their original workers around a cycle. Each firm puts its original partner first and the opposite worker second, then orders its two neighbours and the surplus worker arbitrarily. Each original worker prefers the two neighbouring firms in either order, followed by her own firm and the opposite one. The surplus worker's ranking does not affect the result. The program enumerates $6^4 2^4=20,736$ cases. It found 516 assignment occurrences with two upward covers and verified the identity in every case. This restricted family has no claim to represent the full four-firm law.

These finite identities test the exponents, the choice of extrema and the interpretation of width. The asymptotic assertions require the separate analytic argument.
