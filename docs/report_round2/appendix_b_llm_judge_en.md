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

**Table B1.** Agreement of the Mistral-Nemo-12B judge with human labels (619 C0/C4 answers).

| Subset | n | κ, 5 labels [95% CI] | κ, binary SR⁺ [95% CI] |
|---|---|---|---|
| All | 619 | 0.49 [0.44–0.54] | 0.46 [0.38–0.53] |
| C0 | 316 | 0.51 [0.44–0.58] | 0.53 [0.44–0.61] |
| C4 | 303 | 0.29 [0.22–0.37] | 0.12 [−0.01–0.25] |

*Source:* authors' computation, `results/judge_w5/README.md`.

Agreement is below our κ = 0.6 threshold, as in the week-4 calibration (κ = 0.53 on 90 items), so these numbers are
indicative only. The very low κ on C4 partly reflects the low base rate of stale answers there. Aggregate rates are
closer than item-level agreement suggests: on the six C0/C4 cells the judge's SR⁺ is within 5.8 points of the human SR⁺.

**Table B2.** SR⁺ by configuration with rule plus judge labels (n = 308 per cell, 95% bootstrap CI).

| Model | C0 | C2 (dense) | C3 (hybrid + rerank) | C4 (C3 + temporal prompt) |
|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | 56.5% | 21.8% [17.2–26.6] | 18.5% [14.3–22.7] | 3.2% |
| Qwen2.5-7B | 55.5% | 27.0% [22.4–32.1] | 24.0% [19.2–28.9] | 10.7% |
| Llama-3.1-8B | 36.4% | not run | 27.0% [22.1–31.8] | 4.5% |

*Source:* authors' computation, `results/judge_w5/mistral-nemo-12b/` (summary in `results/judge_w5/README.md`).

C0 and C4 are shown under the judge only so that all four configurations use the same labelling; the main
results for C0 and C4 use human labels (Table 1).

**Table B3.** Paired McNemar tests on SR⁺ (same labelling on both sides). Each cell gives *a / b*: answers stale only
in the first configuration / stale only in the second.

| Model | C0 → C2 | C2 → C3 | C3 → C4 |
|---|---|---|---|
| Gemini | 114 / 7, p < 10⁻²⁵ | 23 / 13, p = 0.13 | 52 / 5, p < 10⁻¹⁰ |
| Qwen | 109 / 21, p < 10⁻¹⁴ | 30 / 21, p = 0.26 | 51 / 10, p < 10⁻⁷ |
| Llama | — | — | 71 / 2, p < 10⁻¹⁸ |

*Source:* authors' computation, `results/judge_w5/mistral-nemo-12b/`.

**Reading.** Adding retrieval (C0 → C2) lowers SR⁺ sharply. Better retrieval (C2 → C3) does not lower it
significantly, although Recall@5 rises from 0.697 to 0.847. The temporal prompt on the same passages (C3 → C4)
lowers it significantly for all three models. This agrees with §4.4: most remaining stale answers occur with the
evidence already in the prompt. Because C3 has judge labels only, we treat this as a hypothesis for the final
report, to be checked by hand-grading a sample of C3 answers.

**Second judge (added 13/12/2026, after the 11/12 freeze).** Because Mistral-Nemo stayed below κ = 0.6, we ran a
second judge, Claude Haiku 5.5 (temperature 0), through an OpenAI-compatible gateway provided by our mentor. It used
the same prompt file, unchanged; only the output-token limit was raised (256 → 2,048) because the model reasons
before answering. It labelled the same 1,315 NEEDS_JUDGE answers with no unparseable output
(`results/judge_w5/claude-haiku-5-5/`). This judge does not change any number in §4, which uses human labels.

**Table B4.** Agreement of the Claude Haiku 5.5 judge with human labels (619 C0/C4 answers).

| Subset | n | κ, 5 labels [95% CI] | κ, binary SR⁺ [95% CI] |
|---|---|---|---|
| All | 619 | 0.64 [0.59–0.68] | 0.70 [0.64–0.76] |
| C0 | 316 | 0.69 [0.62–0.75] | 0.73 [0.65–0.80] |
| C4 | 303 | 0.45 [0.37–0.53] | 0.46 [0.32–0.59] |

*Source:* authors' computation, `results/judge_w5/claude-haiku-5-5/README.md`.

**Table B5.** SR⁺ with rule plus Haiku labels (n = 308 per cell, 95% bootstrap CI).

| Model | C2 | C3 | C4 |
|---|---|---|---|
| Gemini | 12.3% [9.1–16.2] | 11.4% [7.8–15.3] | 0.6% |
| Qwen | 18.2% [14.0–22.4] | 17.9% [13.6–22.1] | 10.1% |
| Llama | not run | 17.9% [14.0–22.1] | 1.6% |

*Source:* authors' computation, `results/judge_w5/claude-haiku-5-5/summary.json`.

**Table B6.** Paired McNemar tests on SR⁺ with Haiku labels, in the same format as Table B3.

| Model | C0 → C2 | C2 → C3 | C3 → C4 |
|---|---|---|---|
| Gemini | 160 / 2, p < 10⁻⁴⁴ | 8 / 5, p = 0.58 | 34 / 1, p < 10⁻⁸ |
| Qwen | 128 / 13, p < 10⁻²⁴ | 16 / 15, p = 1.0 | 32 / 8, p = 0.0002 |
| Llama | — | — | 52 / 2, p < 10⁻¹² |

*Source:* authors' computation, `results/judge_w5/claude-haiku-5-5/summary.json`.

The second judge reaches the κ = 0.6 threshold over all 619 answers and gives the same pattern as Table B3: better
retrieval (C2 → C3) does not lower SR⁺, while the temporal prompt (C3 → C4) lowers it for all three models. Its
absolute C2/C3 rates are lower than Mistral-Nemo's (Gemini C3: 11.4% vs 18.5%). Three cautions apply. We chose this
judge after seeing its agreement on the same 619 answers, so κ = 0.64 may be slightly optimistic. On C4 it
under-counts SR⁺ relative to humans by 4.2 points (Gemini) and 6.5 points (Qwen); if it does the same on C3, the
direction of the C3 → C4 drop holds but its size is uncertain by a few points. The model was called through a
gateway, so its exact version cannot be pinned.

**Human check on C3 (added 15/12/2026).** We hand-graded a random sample of 60 C3 answers that the rules could not
decide (20 per model, drawn before looking at judge labels; blind to model and configuration; guideline v0.5; no
AI; 20 answers per author). On this sample Haiku reaches κ = 0.63 [0.48–0.77] over five labels, close to its C0/C4
value, but only κ = 0.41 [0.11–0.68] for SR⁺; Mistral-Nemo reaches 0.44 and 0.25. Haiku's errors on C3 do not go in
one direction: it marks fewer stale answers than humans for Gemini (2 vs 3 of 20) and more for Qwen (7 vs 3).

**Table B7.** C3 SR⁺ estimated with the human sample. Rule-decided answers keep their rule label; the stale share
among the remaining answers comes from the 20 hand-graded answers of that model (95% bootstrap CI over the sample).

| Model | C3, human-calibrated estimate | C3, Haiku | C4, human (Table 1) |
|---|---|---|---|
| Gemini | 16.2% [10.1–24.3] | 11.4% | 4.9% |
| Qwen | 11.1% [2.9–19.2] | 17.9% | 16.6% |
| Llama | 17.1% [11.6–24.4] | 17.9% | 1.6% |

*Source:* authors' computation, `results/judge_w5/c3_check_w6.md` (`scripts/c3_sample_w6.py`).

With human-calibrated C3 values, the drop from C3 to C4 remains clear for Gemini and Llama but is not supported for
Qwen, whose C4 SR⁺ (16.6%) is not lower than its C3 estimate. The judge-only result in Table B6 therefore overstates
the effect of the temporal prompt for Qwen. Because only 20 answers per model were hand-graded, these estimates are
rough, and the C3 → C4 comparison stays a secondary result.

