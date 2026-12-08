# Giám khảo LLM tuần 5 — Mistral-Nemo-12B cho C0–C4 (kết quả phụ)

- Giám khảo: `casperhansen/mistral-nemo-instruct-2407-awq`, rev `c83b6438e13051ad1c0f5683635705ee83bb8772`, vLLM 0.34.0 trên Kaggle T4, temperature 0.
- Prompt: `eval/judge_prompt_v1.txt`, **giữ nguyên** từ tuần 4 (không chỉnh theo nhãn tuần 5).
- Chạy bằng `notebooks/06_judge_w5_kaggle.ipynb` (08/12/2026); tổng hợp bằng `scripts/judge_w5_summary.py --judge mistral-nemo-12b`.
- Đầu vào: câu `NEEDS_JUDGE` của bộ chấm luật. Câu luật đã chấm được giữ nguyên nhãn luật (`source: auto`), chỉ câu còn lại mới gửi giám khảo (`source: llm_judge`).
- 1.315 lượt chấm: 619 câu C0+C4 (có nhãn người, dùng đo κ ngoài mẫu) và 696 câu C2+C3 (không có nhãn người). **0 câu không đọc được nhãn.**

## 1. Độ đồng thuận với nhãn người (619 câu C0+C4, nhãn người đã phân xử)

| Tập | n | κ 5 nhãn [CI 95%] | κ SR⁺ nhị phân [CI 95%] |
|---|---|---|---|
| Tất cả | 619 | 0,482 [0,433–0,532] | 0,452 [0,375–0,525] |
| C0 | 316 | 0,497 [0,427–0,567] | 0,507 [0,417–0,595] |
| C4 | 303 | 0,294 [0,216–0,374] | 0,117 [−0,007–0,245] |
| Gemini | 219 | 0,472 | 0,512 |
| Qwen | 267 | 0,487 | 0,445 |
| Llama | 133 | 0,458 | 0,359 |

**Dưới ngưỡng κ 0,6** (đúng như hiệu chỉnh tuần 4: 0,534 trên 90 câu). Vì vậy số SR⁺ của C2, C3 bên dưới chỉ là **kết quả phụ, mang tính xu hướng**; kết quả chính vẫn là C0 so với C4 bằng nhãn người (`results/sr_w5/`).

Dù đồng thuận từng câu chỉ ở mức vừa, **tỷ lệ tổng hợp** của giám khảo lệch nhãn người không quá 5,8 điểm % ở cả 6 ô C0/C4:

| Mô hình | C0 người | C0 giám khảo | lệch | C4 người | C4 giám khảo | lệch |
|---|---|---|---|---|---|---|
| Gemini | 61,4% | 56,5% | −4,9 | 4,9% | 3,2% | −1,6 |
| Qwen | 53,6% | 55,5% | +2,0 | 16,6% | 10,7% | −5,8 |
| Llama | 36,7% | 36,4% | −0,3 | 1,6% | 4,5% | +2,9 |

## 2. SR⁺ theo cấu hình (nhãn luật + giám khảo, n = 308 mỗi ô, CI 95% bootstrap)

| Mô hình | C0 | C2 (dense) | C3 (hybrid + rerank) | C4 (C3 + prompt thời gian) |
|---|---|---|---|---|
| Gemini | 56,5% | 21,8% [17,2–26,6] | 18,5% [14,3–22,7] | 3,2% |
| Qwen | 55,5% | 27,0% [22,4–32,1] | 24,0% [19,2–28,9] | 10,7% |
| Llama | 36,4% | — (không chạy C2) | 27,0% [22,1–31,8] | 4,5% |

## 3. McNemar từng cặp (SR⁺, cùng nguồn nhãn ở hai phía, ghép theo câu)

| Mô hình | C0→C2 | C2→C3 | C3→C4 | C0→C3 |
|---|---|---|---|---|
| Gemini | 114 / 7, p < 1e-25 | 23 / 13, **p = 0,13** | 52 / 5, p < 1e-10 | 121 / 4, p < 1e-30 |
| Qwen | 109 / 21, p < 1e-14 | 30 / 21, **p = 0,26** | 51 / 10, p < 1e-7 | 117 / 20, p < 1e-17 |
| Llama | — | — | 71 / 2, p < 1e-18 | 51 / 22, p = 0,0009 |

Ô ghi `a / b`: a = số câu chỉ lỗi thời ở cấu hình trước, b = chỉ lỗi thời ở cấu hình sau.

## Đọc kết quả (thận trọng vì κ < 0,6)

1. **Thêm truy xuất (C0→C2) giảm mạnh SR⁺** ở cả hai mô hình có chạy C2.
2. **Truy xuất tốt hơn (C2→C3) không giảm SR⁺ có ý nghĩa**, dù Recall@5 tăng từ 0,697 lên 0,847. Phù hợp với phân tích PBER: phần lớn câu lỗi thời còn lại xảy ra *khi căn cứ đã có trong prompt*.
3. **Prompt thời gian (C3→C4, cùng đoạn văn) giảm SR⁺ có ý nghĩa ở cả 3 mô hình**. Đây là bằng chứng cho thấy cách yêu cầu mô hình ưu tiên tài liệu quan trọng ngang với chất lượng truy xuất.
4. Llama ở C3 (27,0%) lỗi thời nhiều hơn Gemini và ngang Qwen; khác hẳn ở C4 (Llama chủ yếu từ chối).

**Hạn chế.** C3 chỉ có nhãn giám khảo; trên C4 giám khảo có κ SR⁺ thấp (0,117) vì rất ít câu lỗi thời (tỷ lệ cơ sở thấp làm κ dao động mạnh), dù tỷ lệ tổng hợp vẫn gần nhãn người. Kết luận 2 và 3 nên được xác nhận bằng chấm tay một mẫu C3 nếu còn thời gian (ví dụ 60 câu NEEDS_JUDGE của Qwen C3).

## File

- `<bench>/<cfg>/<model>.jsonl`: một dòng mỗi câu (`question_id, model_id, label, rationale, source, judge_model, cache_key`).
- `summary.json`: κ, ma trận nhầm lẫn người → giám khảo, SR theo ô, McNemar từng cặp (`paired_SRplus`).
- `rates.csv`: SR, SR⁺, tỷ lệ đúng theo mô hình × cấu hình, kèm cận trên khi có nhãn không đọc được (ở lần chạy này bằng cận dưới vì 0 câu lỗi).
