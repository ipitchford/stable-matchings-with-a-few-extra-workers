# Record of AI-assisted checking

This file records how the paper was checked. All of the checking was AI-assisted. **It is not peer review.** No human referee has assessed the paper, and none of its results has been formalised in a proof assistant. The file lists the objections raised and what was done about each.

## Origin of the text

The paper merges two earlier drafts on the same question. They were written independently and used different proof architectures. One proved the main typical-size theorem through an insertion coupling and treated the transition regime in detail (uniqueness, width of the stable set, real moments and tails). The other proved it through an explicit reference law for the two extreme stable matchings and a comparator description of the stable set, and added the sharp second moment, all integer moments and a polynomial lower bound for one extra worker. Where both drafts proved the same statement, the merged paper keeps one proof and records the other as a consistency check.

## What was done

1. **Attempt to break the main theorem first.** The typical-size theorem was checked before anything else: the reference law for the endpoints, the relative determinant estimate, the comparator reduction and the transfer from the reference law to real markets.
2. **Structured review of both drafts** in five roles: editor, methods and proofs, domain specialist (random stable matching), a reader from outside the field, and a devil's advocate. No reviewer reported an error that invalidated a theorem.
3. **Proof audits by a second AI system**, asked only for counterexamples and gaps and not told any expected outcome: one audit for each headline claim (typical size, the exponential law of the number of changing firms, the second moment, the integer moments, the real moments and tails), and a further audit of the lower-bound lemma. A second round checked the introduction and claims table against the body, the explicit typical event, the variance argument, the worker rank-sum proposition, the balanced-moment remark and every number in the checks section. Each audit also ran its own small exhaustive computations.
4. **Line-by-line reading and reconciliation** of the two drafts by the editor, including a hand audit of the lower-bound lemma, a check that the two proofs of the typical-size theorem use equivalent scales and conditions, and a check that the second-moment constants and the integer-moment integrals of the two drafts agree.
5. **Independent computation.** A new exhaustive enumerator in C reproduced the exact moments and pair classes of both drafts and of Atashbar's paper for all markets with n ≤ 3 (up to 111,974,400 profiles). A new simulator, checked against the exact values, produced the illustrative simulations. The three-firm example was confirmed by brute force. All scripts from both drafts were rerun in a fresh copy and matched their recorded outputs.
6. **Sources.** Pittel's paper, Atashbar's paper, the Lean repositories cited and the bibliographic data of every reference were read or checked against their primary sources.

## Objections and dispositions

### Correctness

| Objection | Disposition |
|---|---|
| The two drafts proved the typical-size theorem twice, by different arguments, and gave different lower bounds for one extra worker. | One proof kept (reference law and comparators). The stronger lower bound n^(0.846−ε) is stated; the weaker bound of the other draft is dominated and removed. |
| One draft said it had no upper bound for integer moments in the transition range, while the other proved one. | Not a conflict: the two integrals are equal after a change of variables. Section 12 now says so and points to Theorem 13.1. |
| The lower-bound lemma for one extra worker was long, dense and supported by one draft only. | Moved to Appendix A with its own notation. Audited by hand and separately by the second system. |
| The upper bound for integer moments of order three and more appeared in one draft only. | Audited separately, including the finiteness of the limiting integral, the singular faces and the balanced radial law; exact third and fourth moments at n = 3 agree. |
| "Uniformly on typical sets" in the endpoint section was not defined. | An explicit event is now defined in Section 5.2, and every uniform statement refers to it. |
| In the variance theorem, the step "log F = o_p(√log H)" was asserted without argument. | Now proved by Markov's inequality with a slowly growing threshold, using that the conditional mean of F is exactly k + 1. |
| The lower-bound lemma was stated for one random forest, while its application needs a version uniform over all comparator forests with bounded component size. | The lemma is now stated uniformly over all such forests; Appendix A notes that its constants depend only on the component bound. |
| The cost of excluding fictitious middle edges at partner cells was not displayed in the lower-bound application, and the independence of the permutation from the full comparator data was left implicit. | Section 7 now bounds that cost by min(1, J/m) = o(1) in an enlarged experiment where the full middle data are independent of the permutation, and shows how the two high-probability events combine. |
| The explicit typical event of Section 5.2 used an auxiliary variable that is not part of the candidate data, and it did not contain the concentration of the worker total and of the weighted exit sum. At some admissible points the claimed uniform estimates therefore failed. | The event now uses m/N and includes those concentration statements with a deterministic tolerance tending to zero, together with s ≥ ε; its probability bound is unchanged. |
| The variance argument quoted the conditional mean k + 1 of F after conditioning on derangements, where it holds only for the unrestricted permutation. | The Markov bound is now taken for the unrestricted permutation and its vanishing failure probability transferred, as elsewhere in Section 6; F ≥ 1 is derived from the comparators fixing constant vectors. |
| The abstract and claims table dropped hypotheses: d = o(n) for the tail results, fixed d for the second-order first moment, the growth condition for the central limit theorem; the abstract also said the gap to the mean was "only" a power of log n, when the bounds show it is at least one. | All restored; the abstract now attributes Conjecture 10.1 to the second moment and Conjecture 10.2 to the variance bound. |
| The simulation table stated limits that hold only for d = o(n), and its last row has d = n/10. The n = 4 simulator check had no recorded seed or command. | Caption corrected. The n = 4 check was rerun with a recorded seed (3 × 10^7 samples, every class within three standard errors); the script and its output are included and the full replay reproduces them. |
| The insertion coupling of one draft was hard to verify. | No longer used: the merged paper relies on the other proof. |
| Exact uniformity of the endpoint permutation after conditioning on a derangement fails for small cases. | Correct, and the proof does not use it; the reference law is stated in total variation. |
| A display in the second-moment section claimed uniformity on a range where only a restricted range was proved. | The passage belonged to the removed duplicate proof. |
| An estimate for the unmatched-worker quadratic term was used without being displayed in the integer-moment proof. | Displayed and justified. |
| Equation tags and several symbols clashed between the drafts (two uses each of δ, ρ, h, W, Φ). | Notation unified; Table 2 lists the global symbols. |

### Scope and credit

| Objection | Disposition |
|---|---|
| Heuristic constants in Atashbar's paper could be read as theorems, and the credit for Atashbar's upper-bound argument was imprecise. | Section 1.4 now lists exactly what Atashbar proved (with theorem numbers) and conjectured. |
| Classical structural facts were reproved without citation. | Section 2 cites Gale–Shapley, McVitie–Wilson, Knuth and Gusfield–Irving. |
| The relation to Cowgill's formalisations and to the Left to Solve refutation was stated inconsistently. | Each is now described once, with what it proves; the paper uses none of them. |
| The main theorem undersold the lower bound and the abstract hid how slow the gap is. | The abstract and Theorem 1.1 give both bounds for one extra worker and the factor (log n)^(−0.307) separating typical and mean. |
| Third and higher moments for equal sides diverge relative to the mean cubed while the count is concentrated; this should be said. | Remark after Theorem 13.1. |
| The results might be read as advice about real labour markets. | The scope paragraph in Section 1 says what the model excludes. |
| An outside reader would benefit from the annealed and quenched vocabulary. | One sentence added in Section 1.1. |
| Too many secondary theorems for one paper. | All are kept because each is proved and checked; Section 1.6 gives a reading route for the main answer alone. |

### Points that remain open

- The exact exponent of the typical count with one extra worker. It lies in [0.846, 1]; Section 16 says what would settle it.
- Real moments and tails when N²/n tends to infinity.
- No limit theorem in the paper comes with a rate, and the simulations show slow convergence.
