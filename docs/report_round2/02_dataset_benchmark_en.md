# 2. Dataset and Benchmark (draft, TV1, 07/12/2026)

> Draft for the Round 2 progress report. Numbers are taken from the repository at the date above;
> check them again before submission. Citations to be added from `refs.bib` by TV3.

## 2.1 Legal corpus

The benchmark is grounded in the legal texts that enacted Vietnam's 2025 administrative restructuring.
The corpus contains **39 documents**: the Law on Organisation of Local Government No. 72/2025/QH15,
National Assembly Resolutions 202/2025/QH15 (provincial mergers), 203/2025/QH15 (constitutional amendment
ending the district level), 190/2025/QH15 and 76/2025/UBTVQH15 (transitional rules), and the 34 Standing
Committee resolutions (No. 1654–1687/NQ-UBTVQH15) that rearranged commune-level units in each new province.
All documents were collected as text, not scans, and split into Article–Clause units, giving
**3,888 clauses** with stable identifiers of the form `<doc>#D<article>.K<clause>`.

From the 34 commune-level resolutions we built a **lineage table** that maps each of the **3,321 new
commune-level units** (2,621 communes, 687 wards, 13 special zones) to the **10,559 pre-reform units** it was
formed from, together with the legal clause that created it. For every province, the number of new units in
the table matches the total stated in its resolution. Where a resolution does not name the former province of
an old unit (merged provinces), the old province was inferred from the national unit catalogue; four
ambiguous rows were checked by hand.

## 2.2 Question design

Each item asks about the administrative map **after 1 July 2025** and records the answer a model would give
if it still relied on the pre-reform map (`obsolete_answer`). Questions fall into six groups:

| Group | Purpose | Items |
|---|---|---|
| A. Direct lookup | Current province or commune of a place, number of units, composition | 152 |
| B. Obsolete-premise trap | Questions that presuppose a unit that no longer exists (e.g. a district chairman) | 59 |
| C. Multi-hop spatial | Borders and neighbours that changed because of a merger | 33 |
| D. Before/after | Explicit comparison of the two dates | 29 |
| E. Procedure and authority | Which level now handles a task | 18 |
| F. Rumour | Claims that were officially denied | 17 |
| **Total** | | **308** |

280 items are traps, where the pre-reform answer differs from the current one; 28 are controls, where the
answer did not change, used to detect over-correction. Each item carries a `reference_date`, an answer type
(entity, list, number, yes/no, premise rejection, free text) and aliases used by the rule-based scorer.

## 2.3 Legal grounding

**287 of 308 items** cite the exact clause that supports the gold answer, and every cited clause exists in
the corpus. This clause-level grounding is the main difference from earlier staleness benchmarks: because
the gold clause is known, Recall@k of the retriever can be measured on the same items, and a stale answer can
be traced to one of two causes — the correct clause was not retrieved (retrieval error), or it was retrieved
but the model still answered from its prior (generation error).

## 2.4 Construction and verification

Items were written by two annotators: template-based generation from the lineage table (groups A, B, E) and
manual writing (groups C, D, F), plus an 80-item pilot set. Every item was cross-checked against the source
text by the annotator who did **not** write it; **307 of 308 items** are verified (one item is pending).
Items edited after model runs were re-run before scoring.

## 2.5 Temporal scope

The benchmark and the retrieval corpus share one reference point: the map in force from 1 July 2025.
In 2026 three provinces became centrally-governed cities (Dong Nai from 30 April, Quang Ninh from 1 September,
Bac Ninh from 20 September 2026). Keeping the 2025 scope avoids penalising a RAG system for retrieving the only
documents it has. For the 19 affected items we also record the current answer and accept both when grading.

## 2.6 Exploratory extensions (not used in main results)

A candidate set of 527 further items (v1.1) balances groups A–D at 200 items each when combined with v0.3; it
has had one round of second-annotator review (489 accepted, 38 revised) and is reported only as exploratory.
Groups E and F remain small and are likewise reported as exploratory.
