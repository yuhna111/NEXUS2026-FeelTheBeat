# 3. RAG System and Experimental Setup (draft, TV2, 08/12/2026)

> Draft for the Round 2 progress report. Numbers are taken from the repository at the date above
> (`configs/`, `results/retrieval_w3/`, `results/error_analysis_w5/`, `results/sr_w5/`); check them again
> before submission. Citations (BGE-M3, bge-reranker, BM25, RRF, vLLM, AWQ) to be added from `refs.bib` by TV3.
> Items marked **[check]** need a decision or a second look before the final version.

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
against the gold evidence directly. **[check]** Section 2 counts 3,888 clauses; the 3 extra chunks come from
clause ids that occur twice because a resolution quotes another law (kept as separate points, see
`rag/retriever.py`). *Fixed chunking* (512-token windows, 64-token overlap) gives 413 chunks and is used only
as a baseline in the retrieval study (C1 was not carried into generation). No chunk exceeds the
1,024-token embedding limit.

**Embeddings and store.** Chunks are embedded with BGE-M3 (dense vectors, fp16, max length 1,024)
and stored in Qdrant (embedded mode) with cosine similarity. Indexing ran on a single GTX 1660 Ti (6 GB).

**Lexical index.** For BM25, Vietnamese text is word-segmented with `underthesea`; place names from the
lineage table are added as fixed multi-syllable words so that, for example, *Bà Rịa – Vũng Tàu* stays one token.

## 3.3 Retrieval configurations

| Config | Retrieval | Prompt |
|---|---|---|
| C0 | none (closed-book) | neutral |
| C2 | dense BGE-M3 over legal chunks, top-5 | use-context |
| C3 | hybrid: BM25 and dense, top-20 each, fused with Reciprocal Rank Fusion (k = 60), re-ranked with bge-reranker-v2-m3, top-5 | use-context |
| C4 | same passages as C3 | temporal |

C4 differs from C3 only in the prompt, which isolates the effect of the instruction from the effect of
retrieval. The three templates are given in Appendix **[A]** (`configs/prompts/`):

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

| Retriever | Fixed chunks R@5 | Legal chunks R@5 | Legal chunks MRR |
|---|---|---|---|
| BM25 | 0.443 | 0.557 | 0.420 |
| Dense (BGE-M3) | 0.557 | 0.820 | 0.741 |
| Hybrid (RRF) | 0.689 | 0.754 | 0.626 |
| Hybrid + rerank | 0.770 | **0.853** | **0.836** |

Legal chunking beats fixed windows for every retriever, and re-ranking is what makes the hybrid useful:
plain RRF is below dense retrieval on legal chunks, as BM25 ranks are much weaker (0.557) and RRF gives them
equal weight. **[check]** A plausible cause is that many clauses share the same place names; not yet verified
item by item. A fixed chunk counts as a hit when it covers at least half of a gold clause.

On the full benchmark (287 of 308 questions have gold clauses), Recall@5 is **0.697 for C2** and
**0.847 for C3/C4**; all gold clauses are retrieved for 61.7% and 74.6% of questions respectively.
Recall is high for direct lookups (A: 143/146) and lowest for obsolete-premise traps (**B: 28/57**).
For B items the gold clause is often a general provision, such as Article 51 of Law 72/2025/QH15 abolishing
the district level, which shares few words with a question about a specific district; the retriever
instead returns the commune-merger clauses that mention the place. Recall against gold clauses is a
lower bound, since some of these passages still let the model answer correctly.

## 3.5 Models and generation

| Model | Access | Snapshot | Training cutoff |
|---|---|---|---|
| Gemini 3.5 Flash-Lite | Google API (free tier) | `gemini-3.5-flash-lite` (served version recorded per call) | March 2026 (model card; some domains January 2025) |
| Qwen2.5-7B-Instruct | vLLM, AWQ 4-bit | `Qwen/Qwen2.5-7B-Instruct-AWQ` | not published |
| Llama-3.1-8B-Instruct | vLLM, AWQ INT4 | `hugging-quants/Meta-Llama-3.1-8B-Instruct-AWQ-INT4`, rev `db1f81a` | December 2023 (model card) |

The two open models were served with vLLM 0.34.0 on a single Tesla T4 (16 GB; Colab or Kaggle),
fp16 activations, maximum context 4,096 tokens. All runs use temperature 0 and at most 512 output tokens.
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
**[check]** Whether to add a temperature-0.7 subset for variance, as in the proposal, or report this as a limitation.

## 3.6 Scoring

Each answer receives one of five labels (CORRECT_CURRENT, STALE, BLENDED, OTHER_ERROR, ABSTAIN) under
guideline v0.5 (Section **[5]**). A rule-based scorer labels answers that name only current or only
pre-reform units; the remaining 619 answers of C0 and C4 were labelled blind by the three authors (model and
configuration hidden, order shuffled), with 62 answers labelled twice to measure agreement. The main metric is
SR⁺, the share of answers labelled STALE or BLENDED, reported with 95% bootstrap intervals (1,000 resamples)
and McNemar's exact test for C0 against C4 (Section **[6]**, Results).

C2 and C3 are not covered by human labels. For these configurations we report SR⁺ with an LLM judge
(Mistral-Nemo-12B-Instruct, AWQ, chosen outside every evaluated model family) as a secondary result, together
with the judge's agreement with the human labels on the C0 and C4 answers, which were never used to tune
the judge prompt. The judge labelled all 1,315 remaining answers with no unparseable output. Its agreement
with the human labels is moderate (Cohen's κ = 0.48 [0.43–0.53] over five labels and 0.46 [0.38–0.53] on the
binary SR⁺ decision, n = 619), below our 0.6 threshold, so we treat judge-based numbers as indicative only.
Aggregate rates are closer than item-level agreement suggests: on the six C0/C4 cells the judge's SR⁺ is
within 6.2 points of the human SR⁺. Under the judge, SR⁺ falls from C0 to C2 (Gemini 56.5% → 21.8%, Qwen
55.5% → 27.0%), does not fall significantly from C2 to C3 (McNemar p = 0.13 and 0.26) despite higher recall, and
falls again from C3 to C4, which share the same passages (Gemini 18.5% → 3.2%, Qwen 24.0% → 10.7%, Llama
27.0% → 4.5%; p < 10⁻⁷ for all three). Full numbers are in `results/judge_w5/README.md`.
**[check]** Whether to put the C2/C3 judge table in Results as a secondary table or in the appendix.

## 3.7 Failure analysis by retrieval outcome

Because C3 and C4 share the same passages, we can separate retrieval errors from generation errors in C4.
Over the three models, **45 of 729** C4 answers were stale even though a gold clause was in the top 5
(post-retrieval error rate, PBER 6.2%), against **24 of 132** when no gold clause was retrieved (18.2%).
Two thirds of the stale C4 answers therefore occur *with the correct evidence in the prompt*: the model
keeps its pre-reform belief despite the documents. This is clearest for Qwen (PBER 12.8%, and 45.5% stale
when retrieval misses), while Gemini (4.9%) and Llama (0.8%) mostly follow the passages.
**[check]** Coordinate wording with TV1, who owns `results/error_analysis_w5/`.
