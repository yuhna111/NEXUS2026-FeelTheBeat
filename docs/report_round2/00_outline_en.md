# Round 2 Report: Agreed Outline (FeelTheBeat, NEXUS2026-A012)

Agreed: 09/12/2026. Owners write their sections in `docs/report_round2/NN_<name>_en.md`.
Draft to the mentor: **Sun 13/12**. Final edit 14–16/12. Submission: evening of 16/12 (deadline 20:00, 17/12).

**Frozen numbers.** Every number in the report comes from `main` after PR #36. Sources: `results/sr_w5/`, `results/error_analysis_w5/`, `results/judge_w5/`, `outputs/human_w5/`.
After the 11/12 meeting, labels and numbers do not change. If a number in a draft differs from these files, the files win.

**Working title.** Outdated by Reform: Temporal Knowledge Staleness of Large Language Models on Vietnam's 2025 Administrative Restructuring and the Effect of Retrieval-Augmented Generation

---

## 0. Abstract (TV1, written last, ≤ 200 words)
- Problem: the 1 July 2025 reform (63 → 34 provinces; district level abolished; 10,559 → 3,321 commune-level units).
- Data: 308 verified questions grounded in 39 legal documents (3,888 clauses).
- Method: 3 open and commercial LLMs, no retrieval (C0) vs. article-level RAG with a date-aware prompt (C4); 5-label scheme; all non-rule cases graded by hand.
- Headline:
  - Stale-or-blended rate (SR⁺) without retrieval: 35.7–61.4%. With RAG: 1.6–16.6%. McNemar p < 10⁻²⁷ for all three models.
  - Two thirds of the stale RAG answers occur when the correct clause is already in the prompt.

## 1. Introduction (TV1)
1. Context: what changed on 1 July 2025, and why citizens ask chatbots about addresses, authorities and procedures.
2. Problem: knowledge cut-off vs. a single large, dated change, in a low-resource language.
3. Research questions, kept from Round 1:
   - RQ1: How stale are LLM answers?
   - RQ2: What error types occur? Do models accept obsolete premises or repeat denied rumours?
   - RQ3: How much does RAG reduce staleness, and why does it fail when it fails?
4. Contributions (from `paper/related_work.md` §C.3):
   - a benchmark grounded in the law;
   - a 5-label temporal scheme with BLENDED;
   - a separation of retrieval failure from prior bias (Recall@k vs. PBER).
5. Scope note: the 01/07/2025 map is the reference date. The 2026 changes (Đồng Nai, Quảng Ninh, Bắc Ninh) are handled by accepting both answers.

## 2. Dataset and Benchmark (TV1, draft done: `02_dataset_benchmark_en.md`)
2.1 Legal corpus · 2.2 Question design · 2.3 Legal grounding · 2.4 Construction and verification · 2.5 Temporal scope · 2.6 Exploratory extensions.
To do: add citations from `paper/refs.bib`. Cut 2.6 to 3 lines if the report runs long.

## 3. RAG System and Experimental Setup (TV2, draft done: `03_rag_setup_en.md`)
3.1–3.5 as drafted. 3.6 Scoring: keep the method only (rules, then hand grading for NEEDS_JUDGE, v0.5 guideline frozen; LLM judge used only for C2/C3).
Decisions:
- **Move 3.7 (failure analysis) to §4.4**, because it is a result.
- **Move the judge's C2/C3 numbers to Appendix B**, because the judge's κ with humans is below 0.6.

## 4. Results (TV3; Claude drafts 4.1–4.4 from the frozen files, Vinh edits)
- **4.1 Staleness without retrieval (RQ1).** Table 1: SR, SR⁺ and correct-current rate with 95% CI, 3 models × C0/C4 (`results/sr_w5/README.md`). Per-group breakdown (A–D); H1 (commune vs. province), computed from `results/sr_w5/items.csv`.
- **4.2 Error types (RQ2).** Label distribution; BLENDED as a distinct failure; obsolete-premise acceptance in group B; rumours in group F (exploratory). Use one real example per type (`slide_assets_w5.md`).
- **4.3 Effect of RAG (RQ3).** Figure 1: `figures/sr_plus_c0_vs_rag_en.png`. McNemar C0 vs. C4: Gemini 178/4, Qwen 121/7, Llama 107/2. Note that Llama's low C0 SR comes with the lowest correct rate (more OTHER_ERROR and ABSTAIN), so it does not mean better knowledge.
- **4.4 Retrieval failure vs. prior bias.** Moved from 3.7. Recall@5 = 0.847 overall, but group B only 28/57. PBER 6.2% overall; Qwen 12.8%. 23/132 stale when retrieval misses. Table 2 from `results/error_analysis_w5/README.md`.
- **4.5 Inter-annotator agreement (TV3).**
  - Week 4: 100 items, κ = 0.462.
  - Week 5: 62 overlap items. κ = 0.564 [0.39–0.72] over 5 labels; binary SR⁺ κ = 0.758.
  - Main disagreement: CORRECT vs. OTHER_ERROR, which does not affect SR.
  - The 17 disagreements were adjudicated with written reasons and confirmed by the team.
  - The guideline was not tuned after seeing these labels.

## 5. Related Work (TV3)
Prose from `paper/related_work.md` §D, translated and shortened.
**Table 3: comparison with ViAdminShift (arXiv:2611.03171) and the English temporal benchmarks**, starting from §C.1.
Every ViAdminShift cell must be re-checked against the paper itself before it goes in. Mark any cell we could not verify.

## 6. Limitations and Threats to Validity (TV1 + TV3)
- Only 3 models. Built-in web search (planned in Round 1) was not run: say so plainly.
- Single run per configuration. 308 items; groups E and F are small and exploratory.
- Hand grading done by the authors. Moderate 5-label κ.
- Gold-clause Recall is a lower bound (some misses still contain enough information).
- 2026 changes after the reference date.

## 7. Conclusion and Next Steps to the Final (TV1)
Three findings in one paragraph. Plan to 20/12: what will be added (no new experiments unless they are ready by 14/12).

## References (TV3, `08_references_en.md`)
From `paper/refs.bib`, verified entries only (`paper/refs_verification.md`).

## Appendices
- A. Label definitions and decision rules R1–R7 (`eval/metrics_spec.md` §4).
- B. LLM-judge results for C2/C3 (`results/judge_w5/README.md`).
- C. Example items per group.

---

## Figures and tables

| # | Content | Source | Owner |
|---|---|---|---|
| Table 1 | SR / SR⁺ / correct with CI, 3 models × C0/C4 | `results/sr_w5/` | TV3 |
| Figure 1 | SR⁺ C0 vs. RAG | `figures/sr_plus_c0_vs_rag_en.png` | TV2 (done) |
| Table 2 | PBER vs. stale-when-miss by model | `results/error_analysis_w5/` | TV1 (done) |
| Table 3 | Comparison with related benchmarks | `paper/related_work.md` §C.1 | TV3 |
| Table 4 | Benchmark composition by group | `02_dataset_benchmark_en.md` | TV1 (done) |

## Deadlines

| Date | Item |
|---|---|
| Thu 10/12 | Claude draft of §4.1–4.4 to Vinh; Vinh starts §4.5 and §5 |
| Fri 11/12, 9:00 | Meeting: freeze numbers; read §1–5 together |
| Sat 12/12 | Exam, no work |
| Sun 13/12 | TV1 assembles one file and sends it to the mentor; Research Log week 5 by 23:59 |
| 14–16/12 | Edit after mentor feedback; submit evening of 16/12 |

AI use: drafting help from Claude is disclosed in the Research Log. All labels are human. Claude-drafted text is reviewed and rewritten by the section owner.
