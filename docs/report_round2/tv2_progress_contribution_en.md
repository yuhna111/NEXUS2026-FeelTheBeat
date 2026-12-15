# TV2 contribution to the Round 2 Progress Report (for Toản to merge)

> Huy (TV2, RAG & LLM pipeline), 15/12/2026. Organised by the sections the organisers require. Numbers come from `main`
> (frozen 11/12/2026); the Haiku judge (13/12) is a secondary result. The full text is already in §3, §4.4 and
> Appendix B; this file is only a map so the parts can be merged without searching.

## 1. Research question owned by TV2

**RQ3.** When retrieval-augmented generation (RAG) supplies the current legal clause, how often does the model still
give a pre-reform (stale) answer, and how much of the remaining error comes from retrieval versus generation?
Measurable targets: Recall@5 against gold clauses; staleness rate SR⁺ under C0–C4; the prior-bias error rate (PBER),
i.e. SR⁺ restricted to answers whose top-5 passages contain a gold clause.

## 2. Method (§3, done)

- **Corpus:** 3,891 article/clause chunks from the 2025 reorganisation resolutions and laws, indexed with BGE-M3
  (dense) and BM25 (Vietnamese word segmentation with `underthesea`).
- **Configurations (Table 3.1):** C0 closed-book; C2 dense top-5; C3 hybrid BM25 + BGE-M3 (RRF, k = 60) with
  bge-reranker-v2-m3; C4 = C3 passages plus a date-aware prompt.
- **Models (Table 3.3):** Gemini 3.5 Flash-Lite (API), Qwen2.5-7B and Llama-3.1-8B (AWQ 4-bit, vLLM on a T4),
  temperature 0, 308 questions per model and configuration.
- **Choice of chunking (Table 3.2):** clause-level chunks beat fixed 512-token chunks for every retriever
  (hybrid + rerank R@5 0.853 vs. 0.770 on 61 pilot questions).

## 3. Progress of experiments (done)

| Item | Status |
|---|---|
| Retrieval index, BM25, hybrid + rerank | Done (weeks 2–3) |
| Inference C0, C2, C3, C4 for 3 models × 308 questions | Done; Llama has no C2 run |
| Rule + LLM-judge scoring of C2/C3 (Mistral-Nemo-12B) | Done; κ below 0.6, reported as indicative |
| Second judge Claude Haiku 5.5 on all 1,315 judge items | Done 13/12, after the freeze; secondary result |
| Blind hand-labelling of a 60-answer C3 sample to check the judge | TV2 batch done 15/12; waiting for the other two batches |

## 4. Results (obtained vs. expected)

**Obtained (human labels, frozen):**
- Recall@5 = 0.847 for C3/C4, 0.697 for C2 (287 questions with gold clauses).
- SR⁺ C0 → C4: Gemini 61.4% → 4.9%, Qwen 53.6% → 16.6%, Llama 35.7% → 1.6% (McNemar p < 10⁻²⁷ for all three).
- Two thirds of the remaining stale answers had the gold clause in the prompt: PBER 45/729 (6.2%) vs. 23/132 (17.4%)
  when retrieval missed (Table 2). Qwen is the outlier (PBER 12.8%; still stale on 27/59 obsolete-premise questions).
- Retrieval is weakest on obsolete-premise questions (group B, 28/57; 38/57 when equivalent clauses count).

**Obtained, secondary (LLM judge, Appendix B):** with Haiku labels (κ 0.64 / 0.70 against humans), better retrieval
(C2 → C3) does not lower SR⁺ (p = 0.58, 1.0), while the date-aware prompt on the same passages (C3 → C4) does
(p ≤ 0.0002 for all three models).

**Expected, not yet obtained:** agreement of the Haiku judge with the 60-answer C3 hand-labelled sample
(`results/judge_w5/c3_check_w6.md`), if all three batches are finished by 16/12 noon; otherwise listed as future work.

**Contribution:** a reproducible clause-level RAG pipeline for Vietnamese administrative law, and evidence that the
remaining staleness under RAG is mainly a generation problem (prior bias), not a retrieval problem.

## 5. Plan to the Final (proposed, to be agreed by the team)

1. Run the same pipeline on benchmark v1.1 (527 questions) once it is marked verified.
2. Query expansion for district-level questions, to raise group-B recall.
3. C6: C4 with distractor documents (pre-reform texts), to test robustness, as in the master plan.
4. Ablation of the reranker, and repeated runs of one open model to report run-to-run variance.
5. Prompting or decoding changes aimed at prior bias (e.g. asking the model to quote the clause before answering),
   measured by PBER.

## 6. References used in TV2 sections

Chen et al. (2024) BGE-M3; Robertson and Zaragoza (2009) BM25; Cormack et al. (2009) RRF; BAAI (2024)
bge-reranker; Lin et al. (2024) AWQ; Kwon et al. (2023) vLLM; Efron and Tibshirani (1993) bootstrap;
McNemar (1947). All are already in `08_references_en.md`, in the same author–year (APA) style.

## 7. Format check done on TV2 sections (15/12)

Every table in §3, §4.4 and Appendix B now has a number, a title and a *Source:* line. §3 tables are numbered
3.1–3.3 and the appendix tables B1–B6 (two κ tables gained captions). **Toản:** renumber them to match the merged PDF
(the PDF uses A1–A4 for the appendix).

## 8. Draft rows for the Round 2 AI Usage Declaration (TV2 parts)

| AI tool & version | Purpose | Scope | How checked |
|---|---|---|---|
| Claude Code (Anthropic), Claude Opus 5.5 | Coding assistance, debugging, analysis scripts | RAG pipeline, judge and summary scripts (`eval/judge.py`, `scripts/judge_w5_summary.py`, `scripts/c3_sample_w6.py` import), tests | Reviewed by the module owner before merge; pytest; commits marked "Co-Authored-By: Claude" |
| Claude Code (Anthropic), Claude Opus 5.5 | Drafting and language editing | First drafts of §3, the §4.4 material, Appendix B, slide outline and speaker notes | Numbers checked against `results/`; text rewritten and approved by TV2 and TV1 |
| Claude Haiku 5.5 (via mentor's gateway); Mistral-Nemo-12B | Research instrument (LLM-as-a-judge) | Secondary labels for C2/C3 only (Appendix B) | Agreement with blind human labels reported (κ); main results use human labels only |

Not used: assigning human labels, writing benchmark questions or gold answers.
