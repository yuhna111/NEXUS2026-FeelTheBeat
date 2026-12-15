# Material for §4.4 Retrieval failure vs. prior bias (TV2, 09/12/2026)

> Moved from the old §3.7 of `03_rag_setup_en.md`, following the agreed outline. TV1 merges this into the §4.1–4.4
> draft. Sources: `results/error_analysis_w5/README.md` (TV1) and `results/error_analysis_w5/nhan_xet_TV2.md` (TV2).
> All labels are rules plus adjudicated human labels; no AI labels.

## Suggested text

Because C3 and C4 use the same retrieved passages for every question, the C4 answers can be split by whether
retrieval succeeded. Over the three models, **45 of 729** C4 answers were stale (SR⁺) even though at least one gold
clause was in the top 5: the post-retrieval stale rate, which we call the prior-bias error rate (PBER), is **6.2%**.
When no gold clause was retrieved, **23 of 132** answers were stale (17.4%). Two thirds of the stale C4 answers
(45 of 68) therefore occur *with the correct evidence in the prompt*: the model keeps its pre-reform belief despite
the documents.

The models differ sharply (Table 2). Qwen has the highest PBER (12.8%) and is stale in 43.2% of the answers where
retrieval missed. Gemini (4.9%) and Llama (0.8%) mostly follow the passages, and when evidence is missing they
tend to abstain, as the temporal prompt instructs.

**Table 2.** C4 stale answers (SR⁺) by retrieval outcome, 287 questions with gold clauses.

| Model | Gold clause in top 5: stale / total (PBER) | No gold clause: stale / total |
|---|---|---|
| Gemini 3.5 Flash-Lite | 12/243 (4.9%) | 2/44 (4.5%) |
| Qwen2.5-7B | 31/243 (12.8%) | 19/44 (43.2%) |
| Llama-3.1-8B | 2/243 (0.8%) | 2/44 (4.5%) |
| All | 45/729 (6.2%) | 23/132 (17.4%) |

*Source:* authors' computation from human labels and retrieval logs, `results/error_analysis_w5/summary_C4.csv`.

**Retrieval misses on obsolete-premise questions.** Recall@5 is lowest for group B (28/57). The gold clause of most
B questions is a general provision ending the district level (Law 72/2025/QH15 Art. 51 cl. 3, NQ 203/2025/QH15
Art. 2 cl. 2), which shares few words with a question about a specific district. In 10 of the 29 B misses the
retriever returned the neighbouring clause NQ 203/2025/QH15 Art. 2 cl. 3, which states the same fact; counting
it as equivalent, B recall would be 38/57. Gold-clause recall is therefore a lower bound. On these 10 questions
Gemini answered 7 correctly, Qwen was still stale on 5, and Llama abstained on all 10 (26 of the 29 B misses
overall), so Llama's low C4 SR⁺ partly reflects refusals rather than correct answers.

## Notes for the editor

- PBER and the 23/132 figure are frozen after the 11/12 meeting; recheck against `results/error_analysis_w5/README.md`.
- The equivalent-clause count (38/57) is a side note, not a replacement for the frozen 28/57.
- Possible sentence for §7 (next steps): query expansion for district-level questions, or always adding the general
  clause on ending the district level to the context; the reranker does not need changing.
