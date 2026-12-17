# 8. Progress to Date and Plan to the Final

## 8.1 Progress (obtained results)

Table 8.1 lists what was completed in Round 2 (9 November – 17 December 2026). All main numbers were frozen at
09:00 on 11 December 2026 (`docs/report_round2/decisions_1012.md`); later work is reported only as secondary results.

**Table 8.1.** Work completed in Round 2.

| Component | Status | Size |
|---|---|---|
| Legal corpus | Done | 39 legal texts, 3,888 clauses, URL and SHA-256 for every text |
| Commune lineage table | Done | 3,321 new communes ← 10,559 former units; totals match each resolution |
| Benchmark v0.3 | Done | 308 questions (280 trap, 28 control), 307/308 cross-verified, 287 with gold clauses |
| RAG pipeline (C0, C2, C3, C4) | Done | BM25 + BGE-M3 + RRF + bge-reranker-v2-m3; Recall@5 = 0.847 |
| Inference | Done | 3 models × 308 questions; C0, C3, C4 for all models, C2 for Gemini and Qwen |
| Labelling of C0/C4 | Done | 1,848 answers: 1,229 by rules, 619 by blind human annotation; κ (SR⁺) = 0.758 |
| LLM judges for C2/C3 | Done (secondary) | Mistral-Nemo-12B (κ 0.49) and Claude Haiku 5.5 (κ 0.64) on 1,315 answers |
| Human check of the judge on C3 | Done (secondary) | 60 answers labelled blind by three annotators (Table B7) |

*Source:* authors; `docs/research_log.md`, `results/sr_w5/`, `results/judge_w5/`.

## 8.2 Obtained versus expected results

**Obtained.** RQ1–RQ3 are answered with human labels (Section 4): closed-book SR⁺ of 35.7–61.4%, reduced to
1.6–16.6% with clause-level RAG and a date-aware prompt; two thirds of the remaining stale answers occur when the
gold clause is already in the prompt. H1 (commune-level questions are staler than province-level ones) is not
supported; H2 (RAG with a date-aware prompt lowers SR⁺ significantly) is supported.

**Not yet obtained.** (i) The effect of retrieval quality alone (C2 → C3) and of the prompt alone (C3 → C4) with
human labels: the 60-answer C3 sample is too small for firm conclusions. (ii) Configurations C1 (fixed chunks),
C5 (oracle passages), C6 (distractor documents) and a chatbot with web search, registered in Round 1. (iii) The
2026 changes, which are covered only as alternative answers for 19 questions.

## 8.3 Plan to the Final

**Table 8.2.** Planned work from Round 2 to the Final.

| Period | Work | Owner | Expected output |
|---|---|---|---|
| Week 7 (21–27 Dec) | Address the committee's Round 2 comments; fix remaining gold-answer errors as errata | TV1 | Errata list, benchmark v0.3.1 |
| Week 7 | Human labels for a larger C3 sample (≥ 300 answers) to test C2 → C3 and C3 → C4 without an LLM judge | All | SR⁺ for C3 with human labels |
| Week 7 | C5 (oracle passages) and C6 (C4 plus pre-reform distractor texts) | TV2 | Upper bound for RAG; robustness to stale documents |
| Week 8 (28 Dec – 3 Jan) | Query expansion for district-level questions (always add the clause abolishing districts) | TV2 | Group-B Recall@5 and SR⁺ |
| Week 8 | Prompting aimed at prior bias (quote the clause before answering), measured by PBER | TV2, TV3 | PBER per model |
| Week 8 | Release the benchmark with a dataset card; final report and demo | TV1, TV3 | Public dataset, final report |

*Source:* authors' project plan (`Ke_hoach_tong_the_VN-Admin2025`), updated after Round 2.

The plan keeps the frozen Round 2 numbers unchanged; new experiments are reported as additions with their own
labels and confidence intervals.
