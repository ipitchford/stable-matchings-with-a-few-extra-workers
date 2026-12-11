# AI index

Machine-oriented summary of this package. Theorem numbers refer to `manuscript.pdf`.

- **Title:** How many stable matchings does a market with a few extra workers have? Typical counts, moments and tails in random one-to-one markets
- **Author:** Anonymous. **Date:** 11 December 2026. **Licences:** text and outputs CC0-1.0; code MIT.
- **Version and DOI:** 0.1.0-candidate; DOI https://doi.org/10.5281/zenodo.25091515 (concept DOI 10.5281/zenodo.25091514).
- **Status:** AI-assisted; checked internally by AI-assisted proof audits and exact small-market computation; not peer reviewed; no result formalised in a proof assistant.
- **Model:** n firms, n + d workers, independent uniform complete strict preferences, one-to-one. S = number of stable matchings. L = log(1 + n/d), N = n/(dL), h = N²/n, H = min(N, dL).

## Claims

| # | Claim | Status | Where |
|---|---|---|---|
| 1 | For every 1 ≤ d = o(n): S → ∞ and S / E S → 0 in probability; whp H^(log2−ε) max(1,h)^(θ⋆−ε) ≤ S ≤ N H^(log2−1+ε), θ⋆ = (1 + log 2)/2 | proved | Thm 1.1; Thm 5.1, Lemma 6.2, (6.2), (7.1), Lemma 7.1 (App. A) |
| 2 | D/N ⇒ Exp(1) (D = firms with more than one stable partner), jointly with the rank distance | proved | Thm 9.1, Thm 9.2 |
| 3 | liminf Var(log S)/log H ≥ (log 2)²; CLT for log S when log(1+h) = o(√log H) | proved | Thm 6.3 |
| 4 | E S²/E S ~ e^(−2ρ) N² I(h); d = 1: E S² ~ n²/(2e³) with constant term; Atashbar Conjectures 10.1 and 10.2 | proved | Thm 4.6, Cor 4.7, Thm 6.3 |
| 5 | E S^r / E S for every fixed integer r ≥ 3, any d ≥ 1 and d = 0 | proved | Thm 13.1 |
| 6 | P(S = 1) ~ δ e^ρ for every d ≥ 1 | proved | Thm 8.1 |
| 7 | Boolean regime, transition probabilities, excess offers | proved | Thms 8.2, 8.3, 11.1 |
| 8 | Real moments p ≤ 2 and sharp tails when h → h0 < ∞; P(S ≥ E S) = N^(−0.0861…+o(1)) | proved | Thm 12.1, Cor 12.2 |
| 9 | Worker rank sums concentrate at n²/2 when d/n → ∞ | proved | Prop 14.1 |
| 10 | Exact typical exponent at d = 1 (known to lie in [0.846, 1]) | open | Sec 16 |
| 11 | Real moments and tails when h → ∞ | open | Sec 16 |

## Files

- [manuscript.pdf](manuscript.pdf), [manuscript.tex](manuscript.tex) + section files: the paper.
- [code/run_all.py](code/run_all.py): replays all finite checks (see [VERIFICATION.md](VERIFICATION.md)).
- [REVIEW.md](REVIEW.md): objections raised in AI-assisted checking and their dispositions.
- [README.md](README.md): overview; [LICENSE.md](LICENSE.md), `licences/`; [SHA256SUMS](SHA256SUMS).

## Prior work credited

Pittel (2019, Math. Oper. Res. 44:122–146; mean, conjecture); Atashbar (2026, Hexagon 2611.01507v1; second-moment refutation, order n² at d = 1, divergence for all d = o(n)); Ashlagi–Kanoria–Leshno (2017, JPE 125:69–98); Lennon–Pittel (2009); Cowgill (2026, Lean formalisations for equal sides); Atashbar's Lean pull requests 14797 and 15561.
