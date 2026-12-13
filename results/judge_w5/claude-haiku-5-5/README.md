# Giám khảo thứ hai: Claude Haiku 5.5 cho C0–C4 (13/12/2026, sau mốc đóng băng)

> **Kết quả bổ sung cho báo cáo cuối (20/12).** Không thay số nào của báo cáo vòng 2 đã đóng băng ngày 11/12.
> Kết quả Mistral-Nemo (`../mistral-nemo-12b/`) giữ nguyên.

- Model: `claude-haiku-5-5` qua cổng OpenAI-compatible do mentor cấp (`byok/xsi/claude-haiku-5-5`), temperature 0.
- Prompt: `eval/judge_prompt_v1.txt` **giữ nguyên** (cùng prompt với Mistral-Nemo, không chỉnh theo nhãn người).
- `--max-tokens 2048`: Haiku 5.5 suy nghĩ ngầm trước khi trả lời (tối đa 1.846 token ra), với giới hạn cũ 256 thì câu trả lời bị cắt rỗng.
- Lệnh (mỗi file một thư mục cache riêng):
  `python -m eval.judge outputs/<bộ>/<cfg>/<model>.jsonl --bench data/benchmark/benchmark_v0.3.jsonl --provider openai --model byok/xsi/claude-haiku-5-5 --only-pending --max-tokens 2048 --out results/judge_w5/claude-haiku-5-5/<bộ>/<cfg>/<model>.jsonl`
- Tổng hợp: `python scripts/judge_w5_summary.py --judge claude-haiku-5-5`.
- 1.315 lượt chấm, **0 câu lỗi định dạng**. 4,83 triệu token vào, 0,65 triệu token ra, khoảng 0,8 $ theo giá niêm yết của Anthropic.

## 1. Độ đồng thuận với nhãn người (619 câu C0+C4, nhãn đã phân xử)

| Tập | n | κ 5 nhãn [CI 95%] | κ SR⁺ nhị phân [CI 95%] |
|---|---|---|---|
| Tất cả | 619 | **0,636** [0,590–0,681] | **0,703** [0,644–0,760] |
| C0 | 316 | 0,687 [0,621–0,747] | 0,727 [0,651–0,797] |
| C4 | 303 | 0,449 [0,366–0,532] | 0,458 [0,318–0,590] |
| Gemini | 219 | 0,644 | 0,733 |
| Qwen | 267 | 0,599 | 0,645 |
| Llama | 133 | 0,666 | 0,753 |

**Vượt ngưỡng κ 0,6** trên toàn bộ 619 câu, khác với Mistral-Nemo (κ 5 nhãn 0,49, κ SR⁺ 0,46). Trên riêng C4, độ đồng thuận vẫn ở mức vừa.

Độ lệch SR⁺ tổng hợp so với người (điểm %):

| Mô hình | C0 người | C0 Haiku | lệch | C4 người | C4 Haiku | lệch |
|---|---|---|---|---|---|---|
| Gemini | 61,4% | 63,6% | +2,3 | 4,9% | 0,6% | −4,2 |
| Qwen | 53,6% | 55,5% | +2,0 | 16,6% | 10,1% | −6,5 |
| Llama | 35,7% | 35,1% | −0,6 | 1,6% | 1,6% | 0,0 |

Haiku hơi đánh giá thấp SR⁺ ở C4 (Gemini, Qwen). Trên cả 619 câu, chỗ lệch hay gặp nhất liên quan đến lỗi thời là câu người chấm STALE nhưng Haiku chấm ABSTAIN (15 câu) hoặc BLENDED (12 câu).

## 2. SR⁺ theo cấu hình (nhãn luật + Haiku, n = 308 mỗi ô, CI 95% bootstrap)

| Mô hình | C0 | C2 (dense) | C3 (hybrid + rerank) | C4 (C3 + prompt thời gian) |
|---|---|---|---|---|
| Gemini | 63,6% | 12,3% [9,1–16,2] | 11,4% [7,8–15,3] | 0,6% |
| Qwen | 55,5% | 18,2% [14,0–22,4] | 17,9% [13,6–22,1] | 10,1% |
| Llama | 35,1% | — | 17,9% [14,0–22,1] | 1,6% |

## 3. McNemar từng cặp (SR⁺, cùng nguồn nhãn hai phía, ghép theo câu)

| Mô hình | C0→C2 | C2→C3 | C3→C4 |
|---|---|---|---|
| Gemini | 160 / 2, p < 1e-44 | 8 / 5, **p = 0,58** | 34 / 1, p < 1e-8 |
| Qwen | 128 / 13, p < 1e-24 | 16 / 15, **p = 1,0** | 32 / 8, p = 0,0002 |
| Llama | — | — | 52 / 2, p < 1e-12 |

## Đọc kết quả

1. Với giám khảo đạt ngưỡng, **hai kết luận của Phụ lục B được lặp lại**: truy xuất tốt hơn (C2→C3) không giảm SR⁺, còn prompt thời gian trên cùng đoạn văn (C3→C4) giảm có ý nghĩa ở cả 3 mô hình.
2. Mức SR⁺ tuyệt đối ở C2/C3 theo Haiku thấp hơn theo Mistral-Nemo (ví dụ Gemini C3: 11,4% so với 18,5%). Hướng thay đổi giữa các cấu hình thì giống nhau.

**Hạn chế.**
- Nhóm thử hai giám khảo trên cùng 619 câu rồi mới chọn, nên κ 0,64 có thể hơi lạc quan. Muốn chắc hơn thì chấm tay một mẫu nhỏ C3 (khoảng 60 câu) để kiểm tra lại.
- Haiku đánh giá thấp SR⁺ ở C4. Nếu ở C3 nó cũng đánh giá thấp tương tự thì mức giảm C3→C4 vẫn đúng hướng, nhưng độ lớn có thể sai lệch vài điểm %.
- Model gọi qua cổng trung gian của mentor, nên không ghim được phiên bản cụ thể. Mọi lượt gọi được lưu cache trong `.llm_cache/haiku__*` trên máy TV2 (không đưa lên git).
