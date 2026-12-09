<!--
§5 (TV3). Draft 09/12/2026, Claude-assisted; reviewed by Vinh.
Sources: paper/related_work.md §C.1, §C.2, §D (v0.3); paper/refs.bib; paper/refs_verification.md.
Checked 09/12 against arXiv abstracts/PDF: ViAdminShift arXiv:2611.03171 v1 (abstract, §3.1, §3.2, §3.5, §3.7, §4.5, §5.4, §6.4,
Ethics and Data Statement); TimeQA arXiv:2108.06314 abstract (46% vs 87%); ClashEval arXiv:2404.10198 abstract ("over 60%").
ViAdminShift author names: as written on arXiv, without diacritics; Vietnamese order (family name first), cited as "Phan and Nguyen" (TV3, 09/12).
-->

## 5. Related Work

Our work connects three lines of research: question answering over facts that change with time, conflicts between what a model remembers and what it is given, and the evaluation of RAG systems. We also compare it with ViAdminShift, a recent benchmark built on the same 2025 reform.

**Time-sensitive questions and knowledge updates.** A language model only knows the world up to its training cut-off (Cheng et al., 2024), but many facts change after that. TimeQA (Chen et al., 2021) builds questions from time-varying facts in WikiData. The best model (FiD) reached only 46% accuracy, against 87% for humans. StreamingQA (Liska et al., 2022) attaches a date to each question and answers it from dated news. It shows that updating the retrieval index helps a model adapt, but does not fully replace retraining. RealTime QA (Kasai et al., 2023) also asks about current events. FreshQA (Vu et al., 2024) separates never-changing, slow-changing and fast-changing questions, plus questions with false premises. All models do clearly worse on fast-changing and false-premise questions. These benchmarks are in English and are made of many separate events. Our benchmark instead covers one large change with a single effective date (1 July 2025) in Vietnamese.

**ViAdminShift.** The closest work to ours is ViAdminShift (Phan and Nguyen, 2026). It is a Vietnamese benchmark built from the same reform, with 7,995 items and 2,281 retrieval passages. Its passages come from Vietnamese Wikipedia revisions before and after the reform (1,002) and from template passages generated from the official tables (1,279). The resolutions were used to check the mapping, not as retrieval sources. Its results also show that many models still give the old administrative map. We do not compete with ViAdminShift on size. Instead, our benchmark adds four things:

1. **Primary legal sources at clause level.** Our 308 questions and our retrieval corpus come from 39 legal documents split into 3,888 clauses. The gold clause for each question is known, so we can measure Recall@k directly.
2. **A label for mixed answers.** ViAdminShift has a "both" label for answers that give both the old and the new name. Our BLENDED label is wider: it covers any answer that mixes the old and new structure, for example a correct new province together with a district authority that no longer exists.
3. **Obsolete-premise traps at district level.** ViAdminShift has control items for units that did not change, and its old-address items name abolished districts. However, it has no false-premise traps that treat an abolished district as if it still exists. Our group B asks such questions directly.
4. **Separating retrieval failure from prior bias, and practical questions.** ViAdminShift does not report a retrieval-recall metric; its only evidence of prior bias is indirect, comparing answers given old and new passages together with answers given the new passage alone. We report Recall@5 and PBER separately (Section 4.4). We also add questions on procedures (group E) and on officially denied rumours (group F), which ViAdminShift does not cover.

**Conflicts between memory and context.** Xu et al. (2024) group knowledge conflicts into three types: context vs. memory, between contexts, and inside memory. Longpre et al. (2021) create context–memory conflicts by replacing the answer entity in a passage. They find that QA models often rely too much on what they memorised, which can lead to hallucination (see also Ji et al., 2023). Xie et al. (2024) show that LLMs can accept evidence that goes against their memory if the evidence is coherent, but they still prefer evidence that agrees with what they already believe. ClashEval (Wu et al., 2024) changes the answer inside retrieved documents by different amounts and measures prior bias and context bias. Models often follow a wrong document over their own correct answer, in more than 60% of cases. In all of these studies the conflict is made artificially, and the document is the wrong side. In our setting the conflict is natural and goes the other way: the legal text is correct and the model's memory is out of date. Our PBER follows the idea of prior bias in ClashEval, but we only count questions where the gold clause is actually in the top-5 retrieved passages. This lets us separate retrieval failure from the model not trusting a correct document.

**Evaluating RAG.** RAG (Lewis et al., 2020) adds outside knowledge at answer time. RAGAs (Es et al., 2024) uses an LLM to score faithfulness to the context and relevance without gold answers. ARES (Saad-Falcon et al., 2024) trains small judges and uses a small set of human labels to give confidence intervals. Both measure whether an answer follows the context, not whether it is still true. If the retriever returns a pre-reform text saying "Hội An belongs to Quảng Nam" and the model repeats it, the answer is faithful but outdated. This is why we use labels with a time meaning (CORRECT_CURRENT, STALE, BLENDED, OTHER_ERROR, ABSTAIN) and measure agreement against human labels (Section 4.5).

**Table 3.** Comparison with related benchmarks. ✓ = yes, ✗ = no, — = not applicable. Cells for the English benchmarks come from `paper/related_work.md` §C.1; cells for ViAdminShift were checked against the paper (arXiv:2611.03171 v1).

| | TimeQA | StreamingQA | FreshQA | Longpre / Xie | ClashEval | RAGAs / ARES | ViAdminShift | **Ours** |
|---|---|---|---|---|---|---|---|---|
| Main focus | Time reasoning | Adapting to new knowledge | Up-to-date answers | Memory vs. context | Conflicts in RAG | RAG quality | Knowledge of the 2025 reform | **Staleness and RAG after the 2025 reform** |
| Vietnamese | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | **✓** |
| Knowledge source | Wikipedia / WikiData | News | Web search | Edited passages | Perturbed documents | Input context | Wikipedia revisions + template passages from official tables | **39 legal documents, 3,888 clauses** |
| One large dated change | ✗ | ✗ | ✗ | ✗ | ✗ | — | ✓ | **✓** |
| Natural (not artificial) conflict | — | ✓ | ✓ | ✗ | ✗ | — | ✓ (most new passages are templates) | **✓** |
| False-premise questions | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ (no false-premise set; old-address items name abolished districts) | **✓ (group B, district level)** |
| Control items (answer did not change) | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✓ | **✓ (28 items)** |
| Label for mixed old/new answers | ✗ | ✗ | partly (strict mode) | ✗ | ✗ | ✗ | partly ("both" label) | **✓ (BLENDED)** |
| Retrieval failure vs. prior bias | ✗ | partly | ✗ | — | ✗ | partly | ✗ (no recall metric; indirect evidence only) | **✓ (Recall@5 vs. PBER)** |
| Procedures and denied rumours | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | ✗ | **✓ (groups E, F)** |
