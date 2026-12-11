# Verification record

The theorems rest on the proofs in `manuscript.pdf`. The programs here check finite statements only: exact values for small markets, finite identities used in the proofs, and counting conventions. They cannot check an asymptotic estimate. The simulations are illustrations.

## How to replay

In `code/`, with Python 3.10 or later, a C compiler, and the packages `mpmath` and `reportlab` (used only for the figure data):

    python3 -B run_all.py           # about 3 minutes on a laptop, one thread
    python3 -B run_all.py --full    # also regenerates the six simulation files and the n = 4 run (much longer)

Each step prints `PASS` or `FAIL`, and the run ends with `ALL PASS`. Every comparison is exact: parsed JSON for the enumeration and structural checks, byte equality for the other recorded outputs. The scripts contain no `assert` statements, so they also check under `python3 -O`.

Last replay: 11 December 2026, `run_all.py --full` in a fresh copy of this folder, CPython 3.14.7 on arm64 macOS, one thread: all 23 steps `PASS` (including byte-identical regeneration of the six simulation files and the n = 4 pair-class run), 668 s. The quick replay alone took 153 s.

## What each check covers

Older scripts use the letter V for the number D of firms with more than one stable partner, and "surplus" for d.

| Folder / file | Checks | Bears on |
|---|---|---|
| `exact/enum_exact.c` → `enum_n_d.json` | Exhaustive enumeration of all preference profiles (first firm's list fixed by symmetry) for (n, d) = (2, 0..3) and (3, 0..2), up to 111,974,400 profiles. Histogram of S and D, power sums of S, pair classes T_ab. Counts profiles where the firm-optimal matching is missing or two stable matchings leave different workers unmatched (zero in every case). | Table 3; Lemma 4.1 at small n; structure facts of Section 2 |
| `exact/simulate.c` | Firm-proposing deferred acceptance plus enumeration of all stable matchings by reversing exposed cycles. Checked against the exact mean at n = 3, d = 1 in every replay. | Table 4 (illustration) |
| `exact/mc/`, `exact/summarise_mc.py` | Raw outputs of the six simulations (seed n + d) and the script that recomputes Table 4. | Table 4 |
| `exact/n4_classes.py` → `mc_n4_d1_classes.json` | Simulated pair classes at n = 4, d = 1 (`simulate 4 1 30000000 4 1`, seed 4) with standard errors, against all exact classes from `structure/finite.json`; largest deviation 2.68 standard errors. | Section 15.3; sanity check of the simulator |
| `exact/example_three_firms.py` | Brute force: the three-firm example of Section 2 has exactly three stable matchings for every ranking of the extra worker. | Section 2 |
| `structure/finite.py` | Pair classes T_ab by three independent methods (integral, rank counting, direct bit sets) for n ≤ 5, d ≤ 3, with overlaps compared. Agreement with the seven second moments and two four-firm probabilities in Atashbar's paper. | Lemma 4.1, Theorem 4.6 (finite values) |
| `structure/extend.py` | Exact integration of the pair formula for (3,1), (4,2), (5,1), (6,1). | Lemma 4.1 |
| `structure/identity.py`, `identity.md` | The cover form of the list-shortening identity on every profile for (2,1..3), (3,1..2), and a restricted four-firm family. | identity (9.1) behind Theorem 9.1 |
| `structure/pgf.py`, `excess.py` | The shortening identity and its excess-offer variant by exact polynomial arithmetic and quadrature over prefixes. Each also shows that two plausible wrong versions fail. | Sections 9–11 |
| `structure/rotation_check.py` | Successor test and doubling criterion on 25,123 reduced graphs with up to four firms. | Lemma 2.1, Section 8 |
| `structure/chords.py`, `chord_direct.py` | The compressed counts F_ℓ(σ) and their power sums by two implementations. | Theorem 12.1 |
| `tuples/audit.py` | Direct ordinal counts by orientation against exact score integrals for (2,1..3), (3,1); two prescribed four-firm orientations. | Lemma 4.1 |
| `tuples/path_counts.py` | Path multiplicities and repeated-pair exclusions for (n,r) = (3,3), (3,4), (4,3). | Section 13 |
| `tuples/verify_tuple_integral.py` | Exact r-tuple integrals for all ordered triples and quadruples at n = 3, d ∈ {0,1}; reproduces E S^3 and E S^4. | Theorem 13.1 (finite values) |
| `tuples/check_feedback.py` | S = 2^K F against all stable assignments on 6,800 instances: all derangements of 2–5 moved labels, all legal forests with at most two middle edges, all local orders. | Lemma 6.2 |
| `tuples/verify_comparators.py` | E_π F = k + 1 and simultaneous cycle switching on four six-wire networks, every permutation and input. | Lemma 6.2, Appendix A |
| `figure/transition.py` | Closed forms of the two curves in Figure 1 against independent quadrature at five arguments; writes `transition.csv`. | Figure 1, Theorem 8.3 |

## What was not checked by computation

- No asymptotic statement, rate or constant was verified numerically; the simulations converge slowly and are consistent with, but cannot confirm, the limits.
- The typical exponent for one extra worker was not estimated.
- No result was formalised in a proof assistant. The Lean projects cited in the paper prove other statements (the refutation of Pittel's bounded-ratio conjecture for one extra worker, and two results for equal sides); none of them covers a theorem of this paper.

## Provenance

The scripts in `structure/` and `tuples/` come from the two earlier drafts that the paper merges, with every `assert` replaced by an explicit check that raises an error; their recorded outputs are unchanged. The programs in `exact/` and `run_all.py` were written for this release.
