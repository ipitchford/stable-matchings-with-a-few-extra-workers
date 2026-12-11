# How many stable matchings does a market with a few extra workers have?

**Typical counts, moments and tails in random one-to-one markets**

Version 0.1.0-candidate. DOI [10.5281/zenodo.25091515](https://doi.org/10.5281/zenodo.25091515) (all versions: [10.5281/zenodo.25091514](https://doi.org/10.5281/zenodo.25091514)).

Start with **manuscript.pdf**. Section 1 explains the question, states all results and can be read without the proofs.

Take a market with n firms and n + d workers, and let everyone rank the other side independently and uniformly at random. A matching of firms to workers is *stable* when no firm and worker would both rather be with each other than with their assigned partners. The number S of stable matchings measures how much room the market leaves. Pittel computed its mean. With one extra worker the mean is about n/(e log n). Pittel asked whether S is comparable with its mean with positive probability. Atashbar showed that the second-moment method cannot give that.

Main results, with L = log(1 + n/d) and N = n/(dL):

- **The count is typically far below its mean** (Theorem 1.1). For every 1 ≤ d = o(n), S tends to infinity but S / E S tends to zero in probability. With one extra worker, S lies with high probability between n^(0.846 − ε) and n/(log n)^(1.306 − ε), while the mean is about n/(e log n). The gap to the mean is a power of log n, so it appears only slowly.
- **The number of firms with more than one stable partner**, divided by N, converges to a unit exponential law (Theorem 9.1). The variance of log S tends to infinity, and log S is asymptotically normal when N²/n is not too large (Theorem 6.3).
- **The second moment, to the constant term** (Theorem 4.6, Corollary 4.7). With one extra worker, E S² ~ n²/(2e³). This settles Atashbar's Conjecture 10.1; the variance bound of Theorem 6.3 settles Atashbar's Conjecture 10.2.
- **Every fixed integer moment** (Theorem 13.1), also for equal sides.
- **Near the transition** N² ≍ n: the probability of a unique stable matching, the probability that the cycles visible at the firm-optimal matching generate everything, all real moments of order at most two, and sharp tails. For example P(S ≥ E S) = N^(−0.0861…+o(1)) (Theorem 12.1, Corollary 12.2).
- A side result: worker rank sums concentrate whenever d/n → ∞, as Pittel expected (Proposition 14.1).

Open: the exact typical exponent with one extra worker (it lies between 0.846 and 1), and real moments and tails when N²/n → ∞.

## Contents

| Path | What it is |
|---|---|
| `manuscript.pdf`, `manuscript.tex` and the `*.tex` files it inputs | the paper (the bibliography is inside `manuscript.tex`) |
| `transition.csv` | data of Figure 1, drawn by the TeX source |
| `code/run_all.py` | runs every check and compares with the recorded outputs |
| `code/exact/` | exhaustive enumeration of small markets (C), the simulator (C), simulation outputs and their summary, the three-firm example |
| `code/structure/` | exact pair classes, list-shortening identities, successor tests, compressed counts (Python, exact arithmetic) |
| `code/tuples/` | exact r-tuple integrals, path counts, comparator and feedback checks (Python, exact arithmetic) |
| `code/figure/` | draws Figure 1 and records its data |
| `VERIFICATION.md` | what each check covers and how to replay it |
| `REVIEW.md` | record of AI-assisted checking (not peer review) |
| `AI_INDEX.md` | machine-readable summary of claims and files |
| `LICENSE.md`, `licences/` | CC0 1.0 for text and outputs, MIT for code |
| `SHA256SUMS` | checksums |

## Reproducing the checks

In the folder `code/`, with Python 3.10 or later and a C compiler:

    python3 -B run_all.py

This takes a few minutes (the largest exhaustive enumeration covers 111,974,400 profiles) and ends with `ALL PASS`. `python3 -B run_all.py --full` also regenerates the six simulation files and the n = 4 pair-class check from their seeds, which takes much longer. Figure 1 needs `mpmath` and `reportlab`; `run_all.py` uses them to recompute the figure data.

To rebuild the paper, run `tectonic manuscript.tex`, or `latexmk -pdf manuscript.tex` with a TeX installation that includes the mathpazo and URW Palladio fonts and pgfplots. The TeX source reads Figure 1's data from `transition.csv`.

The programs test finite identities and exact small-market values. The theorems rest on the proofs in the paper, not on these computations, and the simulations are illustrations only.

## Status

This paper was prepared with substantial assistance from AI systems, which were used for deriving and checking arguments, writing code and drafting text. It has not been peer reviewed. None of its results has been formalised in a proof assistant; the Lean formalisations cited in the paper are other authors' work on different statements.

Author: Anonymous. Dated 11 December 2026.
