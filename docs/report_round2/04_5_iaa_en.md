# 4.5 Inter-Annotator Agreement (TV3)

Draft 09/12/2026. Sources: `results/iaa_w4_kappa_tv1_tv3.json`, `results/sr_w5/iaa_w5.json`, `results/sr_w5/README.md`, `outputs/human_w5/adjudicated_w5.jsonl`, `docs/guideline_v05_proposal.md`.

---

Every label in Sections 4.1–4.4 that the automatic rules could not assign (NEEDS_JUDGE) was graded by hand by the three authors, blind to model and configuration. We measured agreement between annotators in two rounds.

**Calibration round (week 4).** TV1 and TV3 independently labelled 100 answers. The answers were sampled, stratified by group A–F, from earlier runs of Gemini and Qwen under C0 and C3 on benchmark v0.3, and labelled under guideline v0.4. The two annotators agreed on 65 of 100 items: κ = 0.462 (95% bootstrap CI 0.34–0.58) over five labels and κ = 0.576 for STALE vs. the rest. The largest group of disagreements (11 of 35) lay on the STALE/OTHER_ERROR boundary. These were mostly wrong answers that matched the pre-reform situation without naming an abolished unit, and group-B refusals that repeated the false premise. These cases led to rules R4–R7 of guideline v0.5 (Appendix A). On the mentor's advice, v0.5 was then frozen *before* the main grading round and was not changed after the week-5 labels were seen. Week-4 labels are not used in any number in Sections 4.1–4.4.

**Main grading round (week 5).** The 619 NEEDS_JUDGE answers from the reported runs (3 models × C0/C4) were split among the three annotators under guideline v0.5. A random 10% (62 answers) was given to two different annotators. Annotators did not know which items were double-graded. Table 5 reports agreement on these 62 items, computed on the independent labels before adjudication.

**Table 5.** Agreement on the 62 double-graded answers, week 5 (bootstrap 1,000 resamples, seed 0).

| Measure | n | Agreed | κ |
|---|---|---|---|
| Five labels | 62 | 45 | **0.564** (95% CI 0.39–0.72) |
| Binary SR⁺: STALE ∪ BLENDED vs. rest | 62 | | **0.758** |
| Binary SR: STALE vs. rest | 62 | | 0.723 |
| Binary: CORRECT_CURRENT vs. rest | 62 | | 0.616 |
| Pair TV1 + TV2 | 13 | 8 | 0.454 |
| Pair TV1 + TV3 | 19 | 12 | 0.450 |
| Pair TV2 + TV3 | 30 | 25 | 0.709 |

Agreement is higher on the question that drives our main metric, whether an answer contains any obsolete claim (binary SR⁺ κ = 0.758), than on the full five-label scheme. The 17 disagreements break down as follows:
- **9 do not change SR or SR⁺.** The largest type is CORRECT_CURRENT vs. OTHER_ERROR (7 items); the other two are ABSTAIN vs. CORRECT_CURRENT and ABSTAIN vs. OTHER_ERROR.
- **2 change SR but not SR⁺** (BLENDED vs. STALE).
- **6 change SR⁺:** CORRECT_CURRENT vs. STALE (3), BLENDED vs. CORRECT_CURRENT (1), BLENDED vs. OTHER_ERROR (1) and OTHER_ERROR vs. STALE (1).

The per-pair values range from 0.45 to 0.71, but each rests on only 13–30 items, so we do not read the difference as a difference between annotators.

The double-graded sample was drawn at random from all NEEDS_JUDGE answers, so it follows their mix rather than the benchmark's. It contains 20 group-D and 19 group-A answers but only one from group F, and only 7 of the 62 answers come from Llama.

The two rounds are not directly comparable: they differ in items, annotator pairs and guideline version. We therefore report week 4 as calibration and week 5 as the agreement for the reported numbers, not as an improvement from 0.46 to 0.56. [TODO_VERIFY: binary SR⁺ κ for week 4 = 0.549, computed 09/12 from `outputs/iaa_w4/tv{1,3}_labels_100.jsonl`; it is not yet in `results/`. Add it to `results/iaa_w4_kappa_tv1_tv3.json` with a script before the freeze, or delete this note.]

**Adjudication.** TV1 adjudicated all 17 disagreements on 08/12 and wrote a reason for each item (`outputs/human_w5/adjudicated_w5.jsonl`). The whole team then reviewed and confirmed them the same day. TV1 was one of the two original annotators on 12 of the 17 items. In only 3 of these 12 does the final label match TV1's own label; 8 follow the other annotator and 1 differs from both. Overall, 3 of the 17 final labels differ from both original labels (H0167, H0200, H0477). One item (H0180) was first adjudicated as BLENDED; the team changed it to CORRECT_CURRENT because the main claim is correct and the inaccurate historical remark does not assert a pre-reform state. The adjudication cannot change our conclusions: before it, the gap between the lower and upper bounds that these 17 items left on the reported rates was at most 0.65 percentage points (`results/sr_w5/README.md`).

**Limitations.** The annotators are the authors, and one of them also adjudicated. Five-label agreement is moderate (κ = 0.56), mainly because of the CORRECT_CURRENT/OTHER_ERROR boundary, which does not enter SR or SR⁺. The agreement sample is 62 items, so the interval is wide (0.39–0.72).
