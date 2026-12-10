<!-- Abstract. Draft by Claude for TV1, 10/12/2026; TV1 to edit. About 190 words. -->

# Abstract

On 1 July 2025, Vietnam reduced its provinces from 63 to 34, abolished the district level and replaced
10,559 commune-level units with 3,321. Large language models (LLMs) trained before this date may still describe
the old map. We built a benchmark of 308 verified questions grounded in 39 legal documents (3,888
article–clause units), covering direct lookups, questions that presuppose abolished units, multi-hop spatial
questions and before/after comparisons. We tested three LLMs without retrieval and with article-level hybrid
retrieval-augmented generation (RAG) plus a date-aware prompt. We labelled every answer with a five-label
temporal scheme that separates stale answers from answers that blend old and new facts; the 619 answers the rules
could not decide were labelled blind by hand. Without retrieval, 35.7–61.4% of answers were stale or blended,
and models rarely rejected premises about abolished districts. With RAG, this fell to 1.6–16.6% (McNemar
p < 10⁻²⁷ for every model). Two thirds of the remaining stale answers occurred with the correct legal clause
already in the prompt, which points to the model's prior knowledge rather than retrieval as the main remaining
source of error.

**Keywords:** large language models; knowledge staleness; retrieval-augmented generation; administrative
restructuring; Vietnamese; knowledge conflict
