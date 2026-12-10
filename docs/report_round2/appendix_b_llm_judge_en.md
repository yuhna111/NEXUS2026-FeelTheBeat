# Appendix B. LLM-judge results for C2 and C3 (draft, TV2, 09/12/2026)

> Moved from the old §3.6 of `03_rag_setup_en.md`, following the agreed outline. Source: `results/judge_w5/README.md`
> and `results/judge_w5/mistral-nemo-12b/summary.json` on `main`.

**Judge.** Mistral-Nemo-12B-Instruct (`casperhansen/mistral-nemo-instruct-2407-awq`, revision `c83b643`), served with
vLLM 0.34.0 on a Tesla T4 at temperature 0. The judge belongs to none of the evaluated model families. Its prompt
was fixed in week 4 and was not changed after the week-5 human labels were collected. The judge sees the reference date, the question,
the gold answer, the pre-reform names and the model's answer, and returns one of the five labels with a short
rationale. Answers already decided by the rules keep their rule label; only NEEDS_JUDGE answers go to the judge.
It labelled all 1,315 such answers (619 in C0/C4, 696 in C2/C3) with no unparseable output.

**Agreement with human labels.** On the 619 C0/C4 answers graded by hand (after adjudication):

| Subset | n | κ, 5 labels [95% CI] | κ, binary SR⁺ [95% CI] |
|---|---|---|---|
| All | 619 | 0.49 [0.44–0.54] | 0.46 [0.38–0.53] |
| C0 | 316 | 0.51 [0.44–0.58] | 0.53 [0.44–0.61] |
| C4 | 303 | 0.29 [0.22–0.37] | 0.12 [−0.01–0.25] |

Agreement is below our κ = 0.6 threshold, as in the week-4 calibration (κ = 0.53 on 90 items), so these numbers are
indicative only. The very low κ on C4 partly reflects the low base rate of stale answers there. Aggregate rates are
closer than item-level agreement suggests: on the six C0/C4 cells the judge's SR⁺ is within 5.8 points of the human SR⁺.

**Table B1.** SR⁺ by configuration with rule plus judge labels (n = 308 per cell, 95% bootstrap CI).

| Model | C0 | C2 (dense) | C3 (hybrid + rerank) | C4 (C3 + temporal prompt) |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 56.5% | 21.8% [17.2–26.6] | 18.5% [14.3–22.7] | 3.2% |
| Qwen2.5-7B | 55.5% | 27.0% [22.4–32.1] | 24.0% [19.2–28.9] | 10.7% |
| Llama-3.1-8B | 36.4% | not run | 27.0% [22.1–31.8] | 4.5% |

C0 and C4 are shown under the judge only so that all four configurations use the same labelling; the main
results for C0 and C4 use human labels (Table 1).

**Table B2.** Paired McNemar tests on SR⁺ (same labelling on both sides). Each cell gives *a / b*: answers stale only
in the first configuration / stale only in the second.

| Model | C0 → C2 | C2 → C3 | C3 → C4 |
|---|---|---|---|
| Gemini | 114 / 7, p < 10⁻²⁵ | 23 / 13, p = 0.13 | 52 / 5, p < 10⁻¹⁰ |
| Qwen | 109 / 21, p < 10⁻¹⁴ | 30 / 21, p = 0.26 | 51 / 10, p < 10⁻⁷ |
| Llama | — | — | 71 / 2, p < 10⁻¹⁸ |

**Reading.** Adding retrieval (C0 → C2) lowers SR⁺ sharply. Better retrieval (C2 → C3) does not lower it
significantly, although Recall@5 rises from 0.697 to 0.847. The temporal prompt on the same passages (C3 → C4)
lowers it significantly for all three models. This agrees with §4.4: most remaining stale answers occur with the
evidence already in the prompt. Because C3 has judge labels only, we treat this as a hypothesis for the final
report, to be checked by hand-grading a sample of C3 answers.
