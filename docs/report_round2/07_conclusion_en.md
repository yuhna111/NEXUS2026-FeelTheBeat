<!-- §7 Conclusion. Draft by Claude for TV1, 10/12/2026; TV1 to edit. -->

# 7. Conclusion

We measured how stale three LLMs are about Vietnam's administrative map after the reform of 1 July 2025, using
308 questions grounded in the legal texts. Three findings stand out.

First, **without retrieval, staleness is the most common outcome**: 35.7–61.4% of answers describe the old map,
and the models rarely point out that a district in the question no longer exists. Second, **article-level RAG
with a date-aware prompt removes most of this staleness**, to 1.6–16.6%, with large and significant gains for
every model. Third, **retrieval is not the whole story**: two thirds of the stale answers that remain under RAG
occur when the correct clause is already in the prompt, concentrated in one model (Qwen2.5-7B) and in questions
that presuppose abolished units.

For anyone deploying an assistant for public services, this means that adding the new legal texts is necessary
but not enough. The model has to be checked for whether it actually follows those texts over what it remembers,
and questions built on an outdated premise need special handling, both in retrieval and in the prompt.

**Future work.** Retrieval could be improved for district-level questions, for example by query expansion or
by always including the clause that abolishes the district level. A first hand-labelled sample of C3 (60 answers)
suggests that the date-aware prompt helps Gemini and Llama but not Qwen; a larger sample is needed to measure the
effect with human labels. The benchmark can be extended to the 2026 changes and to
chatbots that search the web.
