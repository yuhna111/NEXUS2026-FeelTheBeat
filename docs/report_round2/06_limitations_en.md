<!-- §6 Limitations. Draft by Claude for TV1 (with TV3), 10/12/2026; to edit. -->

# 6. Limitations and Threats to Validity

**Models and settings.** We tested three models, one commercial API model and two small open models. In Round 1
we planned to also test chatbots with built-in web search; we did not run this setting, so our results do not
cover systems that search the live web. Each configuration was run once at temperature 0; we did not measure
variation across runs.

**Benchmark size and coverage.** The benchmark has 308 questions. Groups E (procedures, 18 items) and F (denied
rumours, 17 items) are too small for firm conclusions and are reported as exploratory. The questions use the map
of 1 July 2025 as the reference date. Three provinces changed again in 2026 (Đồng Nai, Quảng Ninh, Bắc Ninh);
for the 19 affected items we accept both the 2025 and the current answer, but newer changes are not covered.

**Human labels.** The hand labels were made by the three authors, not by independent annotators. Agreement is
moderate over five labels (κ = 0.56 on 62 double-labelled answers) and higher for the main metric (κ = 0.76 for
SR⁺). Disagreements were resolved by the team with written reasons. Three labels (Llama, C0, control items) were
revised by their annotator on 10/12 after the results were known, from STALE to ABSTAIN, because the answers were
refusals that named no outdated unit; the original labels are kept in the data. With the original labels, Llama's C0
SR⁺ is 36.7% instead of 35.7% and the C0–C4 McNemar count is 110/2 instead of 107/2; no conclusion changes. The intermediate settings C2 and
C3 were labelled only by LLM judges, so they are reported in Appendix B. The first judge is below our threshold
(κ = 0.49). The second (κ = 0.64) was chosen after its agreement on the same answers was known, under-counts SR⁺ on
C4 by up to 6.5 points, and was called through a gateway whose model version we cannot pin. A hand-graded sample of
60 C3 answers gives only moderate SR⁺ agreement (κ = 0.41) and does not support the C3 → C4 drop for Qwen.

**Metrics.** SR⁺ counts stale and blended answers but not refusals. A model that refuses often can therefore
reach a low SR⁺ without answering correctly; this is the case for Llama under C4 (194 refusals out of 308). We
report the correct rate next to SR⁺ for this reason. Recall@5 is measured against gold clauses and is a lower
bound: in 10 of the 29 group B misses, the retriever returned a neighbouring clause that states the same fact.

**Single corpus.** The RAG system retrieves only from the 39 legal documents in our corpus. In practice, a
deployed assistant would retrieve from mixed sources, including outdated web pages, which may make staleness
worse than in our setting.
