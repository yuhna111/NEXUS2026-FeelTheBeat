# Bảng phụ cho mục 4.1–4.2 (sinh bởi scripts/results_breakdown_w5.py)

## SR⁺ theo nhóm (số câu lỗi thời / số câu)

| Nhóm | Gemini C0 | Gemini C4 | Qwen C0 | Qwen C4 | Llama C0 | Llama C4 |
|---|---|---|---|---|---|---|
| A | 93/152 | 2/152 | 89/152 | 12/152 | 33/152 | 0/152 |
| B | 45/59 | 4/59 | 35/59 | 27/59 | 45/59 | 2/59 |
| C | 21/33 | 2/33 | 20/33 | 6/33 | 17/33 | 0/33 |
| D | 21/29 | 2/29 | 13/29 | 2/29 | 13/29 | 2/29 |
| E | 6/18 | 4/18 | 3/18 | 3/18 | 1/18 | 1/18 |
| F | 3/17 | 1/17 | 5/17 | 1/17 | 1/17 | 0/17 |

## Phân bố 5 nhãn (308 câu mỗi ô)

| Mô hình | Cấu hình | CORRECT_CURRENT | STALE | BLENDED | OTHER_ERROR | ABSTAIN |
|---|---|---|---|---|---|---|
| Gemini | C0 | 54 | 178 | 11 | 64 | 1 |
| Gemini | C4 | 195 | 8 | 7 | 34 | 64 |
| Qwen | C0 | 52 | 164 | 1 | 77 | 14 |
| Qwen | C4 | 175 | 37 | 14 | 28 | 54 |
| Llama | C0 | 41 | 110 | 0 | 126 | 31 |
| Llama | C4 | 95 | 3 | 2 | 14 | 194 |

## 28 câu đối chứng (đáp án không đổi sau cải cách)

| Mô hình | Cấu hình | CORRECT_CURRENT | STALE | BLENDED | OTHER_ERROR | ABSTAIN |
|---|---|---|---|---|---|---|
| Gemini | C0 | 20 | 0 | 1 | 7 | 0 |
| Gemini | C4 | 18 | 0 | 0 | 7 | 3 |
| Qwen | C0 | 23 | 0 | 0 | 5 | 0 |
| Qwen | C4 | 14 | 0 | 0 | 6 | 8 |
| Llama | C0 | 7 | 0 | 0 | 6 | 15 |
| Llama | C4 | 2 | 0 | 0 | 0 | 26 |

## Tỷ lệ trả lời và SR⁺ trên số câu có trả lời (bỏ ABSTAIN)

| Mô hình | Cấu hình | Câu có trả lời | Tỷ lệ trả lời | SR⁺ trên câu có trả lời |
|---|---|---|---|---|
| Gemini | C0 | 307/308 | 99.7% | 189/307 (61.6%) |
| Gemini | C4 | 244/308 | 79.2% | 15/244 (6.1%) |
| Qwen | C0 | 294/308 | 95.5% | 165/294 (56.1%) |
| Qwen | C4 | 254/308 | 82.5% | 51/254 (20.1%) |
| Llama | C0 | 277/308 | 89.9% | 110/277 (39.7%) |
| Llama | C4 | 114/308 | 37.0% | 5/114 (4.4%) |

## H1: cấp xã so với cấp tỉnh, C0, chỉ câu bẫy

| Mô hình | Cấp xã: SR⁺ | Cấp tỉnh: SR⁺ | Cấp xã: OTHER_ERROR | Cấp tỉnh: OTHER_ERROR | Fisher p (SR⁺) |
|---|---|---|---|---|---|
| Gemini | 47/75 (62.7%) | 38/52 (73.1%) | 18/75 | 11/52 | 0.253 |
| Qwen | 39/75 (52.0%) | 42/52 (80.8%) | 32/75 | 8/52 | 0.00129 |
| Llama | 17/75 (22.7%) | 10/52 (19.2%) | 51/75 | 38/52 | 0.667 |

Câu cấp xã: subtype `commune` (nhóm A và B); cấp tỉnh: subtype `province` (nhóm A).
