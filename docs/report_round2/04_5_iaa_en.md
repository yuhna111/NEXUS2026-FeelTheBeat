<!--
§4.5 (TV3). Draft 09/12/2026, Claude-assisted; reviewed by Vinh.
Sources: results/iaa_w4_kappa_tv1_tv3.json (incl. binary_kappa from scripts/iaa_w4_binary.py),
results/sr_w5/iaa_w5.json, results/sr_w5/README.md, outputs/human_w5/adjudicated_w5.jsonl,
outputs/human_w5/cham_tay_w5_key.csv, scripts/sample_kappa_w4.py, docs/guideline_v05_proposal.md.
-->

### 4.5 Inter-Annotator Agreement

When the automatic rules could not decide a label (NEEDS_JUDGE), one of us labelled the answer by hand. We could not see which model or configuration produced the answer. To check how consistent our hand labels are, some answers were labelled by two people, and we measured agreement with Cohen's κ (Cohen, 1960). We did this twice. Week 4 was a test round that we used to improve the guideline. Week 5 covers the labels behind all results in Sections 4.1–4.4. Table 5 shows both rounds.

**Table 5.** Agreement between two annotators, measured on their own labels before any disagreement was resolved. Numbers in brackets are 95% bootstrap intervals (Efron and Tibshirani, 1993; week 4: 5,000 samples; week 5: 1,000 samples).

| | Week 4 (test round) | Week 5 (used for results) |
|---|---|---|
| Answers labelled by two people | 100 | 62 |
| Annotators | TV1, TV3 | three pairs from TV1, TV2, TV3 |
| Guideline version | v0.4 | v0.5 (frozen) |
| Same label | 65 / 100 | 45 / 62 |
| κ, all five labels | 0.462 (0.34–0.58) | **0.564** (0.39–0.72) |
| κ, SR⁺ (STALE or BLENDED vs. other) | 0.549 (0.38–0.71) | **0.758** |
| κ, SR (STALE vs. other) | 0.576 | 0.723 |
| κ, CORRECT_CURRENT vs. other | 0.680 | 0.616 |

**Week 4 (test round).** TV1 and TV3 each labelled the same 100 answers. These answers came from older runs of Gemini and Qwen (C0 and C3, benchmark v0.3). We took a fixed number of answers from each group A–F and left out the 30 pilot questions. They disagreed on 35 answers. The most common case (11 answers) was STALE vs. OTHER_ERROR, usually a wrong answer that matched the old map without naming an old unit. Another 3 were ABSTAIN vs. STALE: group-B answers that refused to answer but still talked about the abolished district as if it existed. We added rules R4–R7 to the guideline (v0.5, Appendix A) to handle these cases. Version v0.5 also makes SR⁺ the main metric, so an answer with any outdated claim counts as stale. Following our mentor's advice, we froze v0.5 before the week-5 labelling and did not change it after seeing the week-5 labels. Week-4 labels are not used in any result in Sections 4.1–4.4.

**Week 5 (used for results).** There were 619 NEEDS_JUDGE answers from the three models under C0 and C4, and we split them among the three of us. We randomly picked 10% of them (62 answers) to be labelled by two people. Annotators did not know which answers were shared. Agreement on all five labels is moderate (κ = 0.564). Agreement on SR⁺, our main metric, is higher (κ = 0.758): we agree more often on *whether* an answer contains outdated information than on its exact label. Of the 17 disagreements:

- **9 do not change SR or SR⁺.** Seven are CORRECT_CURRENT vs. OTHER_ERROR, one is ABSTAIN vs. CORRECT_CURRENT and one is ABSTAIN vs. OTHER_ERROR.
- **2 change SR but not SR⁺.** Both are BLENDED vs. STALE.
- **6 change SR⁺.** Three are CORRECT_CURRENT vs. STALE, and one each is BLENDED vs. CORRECT_CURRENT, BLENDED vs. OTHER_ERROR and OTHER_ERROR vs. STALE.

For each pair of annotators, κ is 0.454 for TV1 + TV2 (13 answers), 0.450 for TV1 + TV3 (19 answers) and 0.709 for TV2 + TV3 (30 answers). These groups are small, so we do not treat the gaps as real differences between people.

The two rounds use different answers, models, annotator pairs and guideline versions. So Table 5 does not show that our agreement "improved" from week 4 to week 5. Week 4 showed us where the guideline was unclear. Week 5 is the agreement that applies to our results.

**Resolving disagreements.** On 08/12, TV1 decided the final label for each of the 17 disagreements and wrote down a reason for each one. The whole team then checked and agreed with these decisions. TV1 had labelled 12 of these 17 answers, but the final label is TV1's own label in only 3 of the 12. In 8 it is the other person's label, and in 1 it is neither. Over all 17 answers, three final labels are different from both original labels (H0167, H0200, H0477). One answer (H0180) was first given BLENDED, but the team changed it to CORRECT_CURRENT: its main point is correct, and its one mistake about history does not claim that the old situation still holds. These 17 answers have very little effect on the results. Before they were resolved, the gap between the lowest and highest possible values of the reported rates was at most 0.65 percentage points.

**Limitations.** The annotators are also the authors, and one of us both labelled answers and made the final decisions. The shared sample is small (62 answers, so the five-label interval is wide: 0.39–0.72). It was drawn at random from the NEEDS_JUDGE answers, so its mix of groups and models is not balanced. It has 20 answers from group D and 19 from group A but only 1 from group F, and only 7 of the 62 answers come from Llama. We discuss these points again in Section 6.
