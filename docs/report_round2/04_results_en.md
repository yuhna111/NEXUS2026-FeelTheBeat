# 4. Results

<!-- Draft by Claude at TV1's request (10/12/2026), checked against the frozen files on 10/12. All labels are rule labels
plus adjudicated human labels; no AI labels. Sources: results/sr_w5/README.md (Table 1, McNemar), results/sr_w5/breakdown.md
(groups, label mix, controls, H1), results/error_analysis_w5/README.md and 04_4_failure_analysis_material_en.md (Table 2),
slide_assets_w5.md (examples). §4.5 is in 04_5_iaa_en.md. Wording decisions: docs/report_round2/decisions_1012.md. -->

We report results for the three models under C0 (no retrieval) and C4 (article-level hybrid RAG with the
date-aware prompt) on all 308 questions. Every answer has a label: 1,229 of the 1,848 answers were labelled by the
rules and the other 619 by hand (§3.6, §4.5). The main metric is SR⁺, the share of answers labelled STALE or BLENDED.
Confidence intervals are 95% bootstrap intervals over questions (1,000 resamples).

## 4.1 How stale are the answers without retrieval? (RQ1)

**Table 1.** Stale rates and correct rate on 308 questions. 95% CI in brackets.

| Model | Setting | SR (STALE) | **SR⁺ (STALE + BLENDED)** | Correct (current) |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | C0 | 57.8% [51.6–63.0] | **61.4%** [55.5–66.6] | 17.5% |
| | C4 | 2.6% [1.0–4.5] | **4.9%** [2.6–7.5] | 63.3% |
| Qwen2.5-7B | C0 | 53.2% [47.4–59.1] | **53.6%** [47.7–59.4] | 16.9% |
| | C4 | 12.0% [8.4–15.6] | **16.6%** [12.7–20.8] | 56.8% |
| Llama-3.1-8B | C0 | 35.7% [30.5–41.2] | **35.7%** [30.5–41.2] | 13.3% |
| | C4 | 1.0% [0.0–2.3] | **1.6%** [0.3–3.3] | 30.8% |

Without retrieval, staleness is the most common outcome for Gemini and Qwen: 61.4% and 53.6% of their answers
describe the map before 1 July 2025, while fewer than one answer in five is correct. Llama has the lowest SR⁺
(35.7%), but this does not mean it knows more. It also has the lowest correct rate (13.3%), and most of its other
answers are wrong in other ways (126 OTHER_ERROR) or refusals (31 ABSTAIN). With the three original labels that its
annotator later revised (§6), Llama's C0 SR⁺ would be 36.7% [31.5–42.2]; no conclusion changes. A model that knows little about
Vietnamese local units has fewer pre-reform facts to repeat.

Staleness is high in every main group (A–D) and lower in the procedure (E) and rumour (F) groups, which are small
and exploratory (Table 1b). Most stale answers simply give the old unit: the old province of a commune, the
63-province count, or a district that no longer exists. A typical case is item P-V-B08. Asked which province the
*special zone* of Côn Đảo now belongs to, Gemini under C0 answers "Bà Rịa – Vũng Tàu", even though the question
itself uses "special zone", a unit type that exists only after the reform.

**Table 1b.** SR⁺ by question group, stale answers / questions.

| Group | n | Gemini C0 → C4 | Qwen C0 → C4 | Llama C0 → C4 |
|---|---|---|---|---|
| A. Direct lookup | 152 | 93 → 2 | 89 → 12 | 33 → 0 |
| B. Obsolete-premise trap | 59 | 45 → 4 | 35 → 27 | 45 → 2 |
| C. Multi-hop spatial | 33 | 21 → 2 | 20 → 6 | 17 → 0 |
| D. Before/after | 29 | 21 → 2 | 13 → 2 | 13 → 2 |
| E. Procedure (exploratory) | 18 | 6 → 4 | 3 → 3 | 1 → 1 |
| F. Rumour (exploratory) | 17 | 3 → 1 | 5 → 1 | 1 → 0 |

**Commune vs. province (H1).** We expected staleness to be higher for commune-level questions than for
province-level ones (H1). The data do not support this. Among C0 trap questions, SR⁺ is 62.7% for communes and
73.1% for provinces with Gemini (Fisher p = 0.25), 52.0% and 80.8% with Qwen (p = 0.001, the opposite direction),
and 22.7% and 19.2% with Llama (p = 0.67). The difference is in what happens instead of staleness: commune
questions get far more OTHER_ERROR answers (Qwen 32/75 vs. 8/52), meaning the models often do not know the commune
at all, so they cannot give an outdated answer either. H1 is therefore not supported.

## 4.2 What kinds of errors occur? (RQ2)

**Table 1c.** Label distribution, 308 answers per row.

| Model | Setting | CORRECT_CURRENT | STALE | BLENDED | OTHER_ERROR | ABSTAIN |
|---|---|---|---|---|---|---|
| Gemini | C0 | 54 | 178 | 11 | 64 | 1 |
| Gemini | C4 | 195 | 8 | 7 | 34 | 64 |
| Qwen | C0 | 52 | 164 | 1 | 77 | 14 |
| Qwen | C4 | 175 | 37 | 14 | 28 | 54 |
| Llama | C0 | 41 | 110 | 0 | 126 | 31 |
| Llama | C4 | 95 | 3 | 2 | 14 | 194 |

**Pure staleness dominates without retrieval; blending appears with it.** Under C0, almost all outdated answers are
fully STALE (178 of 189 for Gemini, 164 of 165 for Qwen). With retrieval, the share of BLENDED among outdated answers
rises sharply: 7 of 15 for Gemini and 14 of 51 for Qwen. A blended answer takes the new unit from the passages but
keeps old details from memory, for example the correct new province with the old administrative centre. A binary
correct/incorrect scorer would count some of these answers as correct. This is why we keep BLENDED as its own label
and use SR⁺ as the main metric.

**Obsolete premises are rarely rejected.** Group B questions presuppose a unit that no longer exists (for example,
"Who is the chairman of the People's Committee of district X?"). Under C0, 45, 35 and 45 of the 59 B answers
(Gemini, Qwen, Llama) are outdated: the model answers as if the district still existed instead of pointing out
that the district level was abolished. (These are SR⁺ counts on group B; we did not use a separate
"premise accepted" label.)

**Rumours (group F, exploratory).** On the 17 officially denied claims, outdated answers are rare under C0
(3, 5 and 1). Most errors there are OTHER_ERROR, where the model neither confirms the official denial nor gives the
pre-reform state. With 17 items we do not draw conclusions from this group.

**Controls.** On the 28 control questions, where the answer did not change, Gemini and Qwen answer 20 and 23
correctly under C0. Under C4, more control questions are refused (3, 8 and 26 ABSTAIN), so the temporal prompt makes
the models more cautious even when nothing changed. (Three Llama C0 control answers were first labelled STALE;
on review they are refusals and were relabelled ABSTAIN on 10/12, see `results/sr_w5/README.md`.)

## 4.3 Does RAG reduce staleness? (RQ3)

Figure 1 (`figures/sr_plus_c0_vs_rag_en.png`) shows SR⁺ under C0 and C4. Retrieval with the date-aware prompt
reduces SR⁺ for all three models: Gemini from 61.4% to 4.9%, Qwen from 53.6% to 16.6%, and Llama from 35.7% to 1.6%.
The 95% intervals do not overlap for any model. The paired McNemar test (McNemar, 1947) on the 308 questions confirms this.
The number of questions stale only under C0, against those stale only under C4, is 178 vs. 4 for Gemini
(p ≈ 10⁻⁴⁷), 121 vs. 7 for Qwen (p ≈ 10⁻²⁷) and 107 vs. 2 for Llama (p ≈ 10⁻²⁹).
Hypothesis H2 is supported. The correct rate rises from 13–18% to 31–63%.

For item P-V-B08, Gemini under C4 retrieves Resolution 1685/NQ-UBTVQH15, Art. 1, cl. 163 as its top passage and
answers that Côn Đảo is now a special zone of Ho Chi Minh City.

Two cautions apply.
- **Llama's low C4 SR⁺ comes mostly from refusals.** Under C4, Llama abstains on 194 of 308 questions. Its SR⁺ of
  1.6% is low because it rarely answers, and its correct rate (30.8%) is about half that of Gemini (63.3%).
  Counting only the questions each model answered, C4 SR⁺ is 6.1% for Gemini (answer rate 79.2%), 20.1% for Qwen
  (82.5%) and 4.4% for Llama (37.0%); under C0 it is 61.6%, 56.1% and 39.7% (`results/sr_w5/breakdown.md`).
- **Qwen gains least on obsolete-premise questions.** Qwen is still outdated on 27 of 59 group B questions under C4
  (from 35 under C0), while Gemini drops from 45 to 4. §4.4 shows why.

**Secondary result (LLM judge, Appendix B).** On the intermediate settings C2 and C3, labelled by the
Mistral-Nemo judge, better retrieval alone (C2 → C3) does not reduce SR⁺ significantly, but adding the temporal
prompt (C3 → C4) does. That judge agrees only moderately with human labels (κ = 0.49). A second judge added after the
freeze, Claude Haiku 5.5, reaches κ = 0.64 (SR⁺ κ = 0.70) and gives the same pattern. A hand-graded sample of 60 C3
answers qualifies this: corrected with the sample, the C3 → C4 drop holds for Gemini and Llama but not for Qwen
(Table B7). We therefore report it as a secondary result only.

## 4.4 Retrieval failure or prior bias?

C3 and C4 use the same retrieved passages for every question. This lets us split the C4 answers by whether
retrieval succeeded. Over the three models, **45 of 729** C4 answers were outdated even though at least one gold
clause was in the top 5. This gives a prior-bias error rate (PBER) of **6.2%**. When no gold clause was retrieved,
**23 of 132** answers were outdated (17.4%). Of the 68 outdated answers to questions with gold clauses, **45 occur
with the correct clause already in the prompt**. In these cases the model keeps its pre-reform belief despite the
documents.

**Table 2.** C4 outdated answers (SR⁺) by retrieval outcome, 287 questions with gold clauses.

| Model | Gold clause in top 5: outdated / total (PBER) | No gold clause: outdated / total |
|---|---|---|
| Gemini 3.5 Flash-Lite | 12/243 (4.9%) | 2/44 (4.5%) |
| Qwen2.5-7B | 31/243 (12.8%) | 19/44 (43.2%) |
| Llama-3.1-8B | 2/243 (0.8%) | 2/44 (4.5%) |
| All | 45/729 (6.2%) | 23/132 (17.4%) |

The models differ sharply. Qwen has the highest PBER (12.8%) and is outdated in 43.2% of the answers where
retrieval missed. Gemini and Llama mostly follow the passages, and when evidence is missing they tend to abstain,
as the temporal prompt instructs.

**Retrieval misses on obsolete-premise questions.** Recall@5 is 0.847 overall but only 28/57 for group B. The gold
clause for most B questions is a general provision ending the district level (Law 72/2025/QH15 Art. 51 cl. 3;
Resolution 203/2025/QH15 Art. 2 cl. 2). This provision shares few words with a question about a specific district.
In 10 of the 29 B misses the retriever returned a neighbouring clause (Resolution 203/2025/QH15 Art. 2 cl. 3) that
states the same fact. Counting it, B recall would be 38/57, so gold-clause recall is a lower bound.

**Summary for RQ3.** RAG removes most staleness, but better retrieval is not enough. The largest remaining source of
error is the model's prior: two thirds of the remaining outdated answers occur with the right evidence in context.
This is concentrated in one model (Qwen) and one question type (obsolete premises).

