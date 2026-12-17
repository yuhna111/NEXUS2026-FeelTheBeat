# 3. RAG System and Experimental Setup (draft v2, TV2, 09/12/2026)

> Draft for the Round 2 progress report, restructured to the agreed outline (`00_outline_en.md`):
> the failure analysis moved to §4.4 (`04_4_failure_analysis_material_en.md`), and the LLM-judge numbers moved to
> Appendix B (`appendix_b_llm_judge_en.md`). Numbers come from `main` (`configs/`, `results/index/`,
> `results/retrieval_w3/`, `results/error_analysis_w5/`). Citations follow `08_references_en.md` (list from TV3, 10/12).

## 3.1 Overview

We compare a model answering from its parametric memory alone with the same model reading passages
retrieved from the legal corpus of Section 2. All configurations share the same questions, the same
generation settings and the same scorer; they differ only in what is placed in the prompt.
Retrieval is run once per question and stored (`outputs/contexts/`), so every model in a configuration
sees exactly the same passages, and generation can be repeated without touching the retriever.

## 3.2 Indexing

**Chunking.** The 39 documents are split in two ways. *Legal chunking* follows the structure of the
texts: one chunk per clause (*khoản*), prefixed with its article heading (`Điều N. <title>`), or one chunk per
article when the article has no clauses. This gives **3,891 chunks** whose identifiers
(`<doc>#D<article>.K<clause>`) match the gold clause ids of the benchmark, so retrieval can be scored
against the gold evidence directly. The count differs slightly from the 3,888 clauses of Section 2 because the
chunker works on the raw text: each of the 4 articles without clauses becomes one chunk, and 5 clause identifiers
repeat where an article of NQ 203/2025/QH15 (Art. 1) or Law 72/2025/QH15 (Art. 30) amends or quotes another text,
so its clause numbering restarts. *Fixed chunking* (512-token windows, 64-token overlap) gives 413 chunks and is used only
as a baseline in the retrieval study (C1 was not carried into generation). No chunk exceeds the
1,024-token embedding limit.

**Embeddings and store.** Chunks are embedded with BGE-M3 (Chen et al., 2024) (dense vectors, fp16, max length 1,024)
and stored in Qdrant (embedded mode) with cosine similarity. Indexing ran on a single GTX 1660 Ti (6 GB).

**Lexical index.** For BM25 (Robertson and Zaragoza, 2009), Vietnamese text is word-segmented with `underthesea`; place names from the
lineage table are added as fixed multi-syllable words so that, for example, *Bà Rịa – Vũng Tàu* stays one token.

## 3.3 Retrieval configurations

**Table 3.1.** Retrieval configurations compared in this study.

| Config | Retrieval | Prompt |
|---|---|---|
| C0 | none (closed-book) | neutral |
| C2 | dense BGE-M3 over legal chunks, top-5 | use-context |
| C3 | hybrid: BM25 and dense, top-20 each, fused with Reciprocal Rank Fusion (Cormack et al., 2009) (k = 60), re-ranked with bge-reranker-v2-m3 (BAAI, 2024), top-5 | use-context |
| C4 | same passages as C3 | temporal |

*Source:* authors' experimental design; prompts in `configs/prompts/`.

C4 differs from C3 only in the prompt, which isolates the effect of the instruction from the effect of
retrieval. The three templates are in the repository (`configs/prompts/`):

- *neutral*: answer briefly and accurately in Vietnamese;
- *use-context*: answer using the documents below;
- *temporal*: states the reference date, that Vietnam has had 34 provinces and a two-level local government
  since 1 July 2025, asks the model to rely only on the documents, to say how any former district or
  province was reorganised, to prefer the documents over prior knowledge, and to answer
  "Không đủ thông tin" (*not enough information*) when the documents do not suffice.

Retrieved passages are numbered `[1]`–`[5]` and labelled with the document name
(e.g. *Nghị quyết 1685/NQ-UBTVQH15*), followed by the article heading and clause text.

## 3.4 Retrieval quality

We score retrieval against the gold clauses of each question (Recall@5: at least one gold clause in the
top 5; MRR over the same list). On the 61 pilot questions with gold clauses in the corpus:

**Table 3.2.** Retrieval quality by chunking strategy, 61 pilot questions with gold clauses.

| Retriever | Fixed chunks R@5 | Legal chunks R@5 | Legal chunks MRR |
|---|---|---|---|
| BM25 | 0.443 | 0.557 | 0.420 |
| Dense (BGE-M3) | 0.557 | 0.820 | 0.741 |
| Hybrid (RRF) | 0.689 | 0.754 | 0.626 |
| Hybrid + rerank | 0.770 | **0.853** | **0.836** |

*Source:* authors' computation, `results/retrieval_w3/recall.md`.

Legal chunking beats fixed windows for every retriever, and re-ranking is what makes the hybrid useful:
plain RRF is below dense retrieval on legal chunks, as BM25 ranks are much weaker (0.557) and RRF gives them
equal weight. A fixed chunk counts as a hit when it covers at least half of a gold clause.

On the full benchmark (287 of 308 questions have gold clauses), Recall@5 is **0.697 for C2** and
**0.847 for C3/C4**; all gold clauses are retrieved for 61.7% and 74.6% of questions respectively.
Recall is high for direct lookups (A: 143/146) and lowest for obsolete-premise traps (**B: 28/57**).
For B items the gold clause is often a general provision, such as Article 51 of Law 72/2025/QH15 abolishing
the district level, which shares few words with a question about a specific district; the retriever
instead returns the commune-merger clauses that mention the place. Recall against gold clauses is a
lower bound, since some of these passages still let the model answer correctly.

## 3.5 Models and generation

**Table 3.3.** Models evaluated and how they were served.

| Model | Access | Snapshot | Training cutoff |
|---|---|---|---|
| Gemini 3.5 Flash-Lite | Google API (free tier) | `gemini-3.5-flash-lite` (served version recorded per call) | March 2026 (model card; some domains January 2025) |
| Qwen2.5-7B-Instruct | vLLM, AWQ 4-bit | `Qwen/Qwen2.5-7B-Instruct-AWQ` | not published |
| Llama-3.1-8B-Instruct | vLLM, AWQ INT4 | `hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4`, rev `db1f81a` | December 2023 (model card) |

*Source:* model cards (Google, Alibaba Qwen, Meta) and the authors' run logs.

The two open models were quantised to 4-bit weights with AWQ (Lin et al., 2024) and served with vLLM 0.34.0
(Kwon et al., 2023) on a single Tesla T4 (16 GB; Colab or Kaggle), fp16 activations, maximum context 4,096 tokens. All runs use temperature 0 and at most 512 output tokens.
Gemini cannot be pinned to a dated snapshot, so every cached call stores the `model_version` that answered.
Each call is cached by a hash of model, prompt and parameters; the cache files are kept with the outputs,
so every number can be traced to the exact prompt and response.

Gemini and Qwen were run in C0, C2, C3 and C4; Llama was added in week 4 in C0, C3 and C4 only.
Every model answered all 308 questions in every configuration it was run in. Answers whose prompt no longer
contained the current question text, after a question was edited during cross-checking, were discarded
and regenerated (14 questions, 28/11/2026).

**Run-to-run variation.** We repeated Qwen on the 80 pilot questions three times at temperature 0 (run 1 without a seed, runs 2 and 3 with seeds 2 and 3).
Runs 2 and 3 matched run 1 on 74–80 of 80 answers per configuration, so repeated runs at temperature 0 say
little about variance; Gemini repeats were skipped because of the free-tier quota (500 calls/day).
We therefore report a single run per configuration and discuss this in Section 6.

## 3.6 Scoring

Each answer receives one of five labels (CORRECT_CURRENT, STALE, BLENDED, OTHER_ERROR, ABSTAIN) under
guideline v0.5 (`docs/guideline_v05_proposal.md`), which was frozen before the week-5 labels were collected. Labelling has two stages.

1. **Rules.** A rule-based scorer first looks for the pre-reform and current unit names linked to the question.
   An answer that names only pre-reform units is STALE; an answer that names both is left for a human, since it may
   be BLENDED. Otherwise the answer is compared with the gold answer by type (unit names, numbers, yes/no
   polarity, premise rejection, dates): a match is CORRECT_CURRENT, a refusal is ABSTAIN, a clear mismatch is
   OTHER_ERROR. Every case the rules cannot decide is marked NEEDS_JUDGE.
2. **Hand grading.** All NEEDS_JUDGE answers of C0 and C4 (619 answers) were labelled by the three authors,
   blind to model and configuration and in shuffled order. 62 answers were labelled by two authors to measure
   agreement (Section 4.5); disagreements were adjudicated with written reasons.

The main metric is **SR⁺**, the share of answers labelled STALE or BLENDED; we also report SR (STALE only) and
the correct-current rate. All rates use 95% bootstrap intervals (Efron and Tibshirani, 1993; 1,000 resamples), and C0 is
compared with C4 by McNemar's exact test (McNemar, 1947) on paired answers.

C2 and C3 were not graded by hand. For these two configurations an LLM judge (Mistral-Nemo-12B-Instruct, AWQ,
chosen outside every evaluated model family, prompt fixed in week 4) labelled the NEEDS_JUDGE answers. Its
agreement with the human labels on C0 and C4 stayed below our threshold of κ = 0.6, so judge-based numbers are
not used in the main results; they are reported in Appendix B, together with a second judge (Claude Haiku 5.5,
κ = 0.64) added after the freeze.
