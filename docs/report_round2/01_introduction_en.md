<!-- §1 Introduction. Draft by Claude for TV1, 10/12/2026; TV1 to edit. Citations follow 08_references_en.md. -->

# 1. Introduction

On 1 July 2025, Vietnam carried out the largest change to its administrative map in decades. The number of
provinces and centrally run cities fell from 63 to 34, the district level of local government was abolished,
and 10,559 commune-level units were merged into 3,321 communes, wards and special zones. Almost every postal
address changed, and so did the authority that handles most everyday procedures.

People increasingly ask AI chatbots practical questions of this kind: which province a commune now belongs to,
which office to go to, whether a district still exists. The large language models (LLMs) behind these chatbots
learn from text collected before a training cut-off (Cheng et al., 2024). A model trained before mid-2025 has
seen the old map many times and the new one rarely or never. It may therefore give an answer that was correct
before the reform and is wrong now. We call such an answer **stale**. Stale answers are harder to notice than
invented ones: the place names are real, the answer sounds familiar, and it was true until recently.

Earlier work on time-sensitive question answering measured staleness on a stream of small, unrelated changes in
English, such as office holders or recent events (Chen et al., 2021; Liska et al., 2022; Kasai et al., 2023;
Vu et al., 2024). Vietnam's reform is different: one large, dated change that affects thousands of related
facts at once, in a language with far less training data. It is a natural test of how LLMs handle a
knowledge update of this kind, and of whether retrieval-augmented generation (RAG) (Lewis et al., 2020) can
fix the problem by giving the model the new legal texts.

We ask three research questions:

- **RQ1.** How stale are LLM answers about Vietnam's post-reform administrative map?
- **RQ2.** What kinds of errors occur, and do models accept questions that presuppose units that no longer exist?
- **RQ3.** How much does RAG reduce staleness, and when RAG fails, is the cause retrieval or the model?

In Round 1 we also stated two hypotheses: staleness is higher for commune-level questions than for
province-level ones (H1), and RAG significantly reduces staleness (H2).

To answer these questions we make three contributions:

1. **A benchmark grounded in the law.** 308 verified questions in six groups, each linked to the legal clause
   that sets its answer and to the answer that was correct before the reform (§2).
2. **A temporal labelling scheme with a separate BLENDED label** for answers that mix the old and new map, used
   for all answers and applied blind by hand wherever the rules could not decide (§3, §4.5).
3. **A separation of retrieval failure from prior bias.** Because every question has a gold clause, we can tell
   whether a stale answer under RAG occurred because the right clause was not retrieved, or despite it being in
   the prompt (§4.4).

Our main findings are that without retrieval 35.7–61.4% of answers are stale or blended; that RAG with a
date-aware prompt reduces this to 1.6–16.6%, supporting H2; that H1 is not supported, because models often do
not know a commune at all and so cannot give its outdated answer; and that two thirds of the remaining stale
answers under RAG occur with the correct clause already in context.

The rest of the report is organised as follows. §2 describes the benchmark, §3 the RAG system and the
experimental setup, and §4 the results and the agreement between annotators. §5 discusses related work,
including the concurrent ViAdminShift benchmark (Phan and Nguyen, 2026). §6 lists the limitations and §7
concludes.
