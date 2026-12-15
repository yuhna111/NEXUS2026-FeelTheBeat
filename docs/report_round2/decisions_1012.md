# Decisions for Round 2 report and slides (10/12/2026)

The team (TV1 for himself and, with their agreement, for TV2 and TV3) asked Claude to settle the open points from the
outline instead of waiting for the 11/12 meeting. These decisions stand unless someone objects at the meeting.

## Results wording (§4)
1. **H1 is reported as not supported.** Commune questions are not staler than province questions under C0; the
   models more often do not know the commune at all (OTHER_ERROR). Qwen shows the opposite direction (p = 0.001).
2. **Group B counts are called "outdated", not "premise accepted".** They are SR⁺ counts on group B; there is no
   separate premise-acceptance label.
3. **Table 1c (label distribution) stays in the main text.** It is the evidence for BLENDED rising under RAG (RQ2).
4. Llama's 3 control STALE labels were revised to ABSTAIN by TV1 on 10/12 (see `results/sr_w5/README.md`) and are
   disclosed in §6.

## Slides
5. **Speakers:** TV1 slides 1–4 and 11; TV2 slides 5, 8, 9; TV3 slides 6, 7, 10. About 3 minutes each.
6. **Slide 10 "Next steps" becomes "Future work"**: post-Round 2 ideas, not commitments before 20/12.
7. Slides are in English. Spoken language, time limit and whether slides are submitted: still to ask the BTC.

## Freeze
8. **Labels and numbers are frozen from 11/12, 09:00.** After that, no label changes. If an error is found, it is
   reported as an erratum in the report, not fixed silently. Frozen files and their SHA-256 at the time of writing:

    56db5d023f5610d7  outputs/human_w5/labels/TV1.jsonl
    46afcdf318d8d8b2  outputs/human_w5/labels/TV2.jsonl
    92c94ccaa3c332cc  outputs/human_w5/labels/TV3.jsonl
    0d200952758e15e4  outputs/human_w5/adjudicated_w5.jsonl
    f42b3ffebbcd51d6  results/sr_w5/summary.csv
    6c3fca53de1c3b0e  results/sr_w5/items.csv
    72bc2badf08a7aa8  results/sr_w5/mcnemar_C0_C4_srplus.csv
    0bb7fbe49dddcef8  results/error_analysis_w5/summary_C4.csv
    3117255ace9e20c6  results/judge_w5/mistral-nemo-12b/summary.json

Hashes are of the files as stored in git (LF line endings); on Windows with autocrlf, compare with `git hash-object` or check out with LF.

## Bổ sung sau mốc đóng băng (13/12)

- Thêm giám khảo thứ hai Claude Haiku 5.5 (PR #46 của TV2) vào Phụ lục A (bảng A3, A4), §3, §4.3 và §6. Đây là kết quả phụ, không đổi số nào ở §4 (nhãn người); hash các file đóng băng ở trên vẫn khớp.
- Sửa script ghép: bảng trong phụ lục đánh số A1–A4 cho khớp tên "Appendix A".
- 15/12: chấm tay mù mẫu 60 câu C3 (TV1, TV2, TV3 mỗi người 20 câu, không dùng AI). Haiku: κ 5 nhãn 0,63, κ SR⁺ 0,41 trên mẫu. Ước lượng SR⁺ C3 hiệu chỉnh bằng nhãn người cho thấy mức giảm C3 → C4 đúng với Gemini, Llama nhưng không thấy ở Qwen. Đã thêm Bảng B7 (Phụ lục A) và sửa câu chữ ở §4.3, §6, §7, slide dự phòng B3, câu hỏi khó. Không đổi số nào ở §4 (nhãn người).
