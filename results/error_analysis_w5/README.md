# Phân tích lỗi tuần 5: lỗi truy xuất và lỗi sinh (cập nhật 08/12/2026, đủ nhãn 3 lô, đã phân xử)

Script: `scripts/error_analysis_w5.py` (Claude viết script theo yêu cầu của TV1; không gán nhãn nào bằng AI).
Nhãn: dùng `auto_label` khi luật chấm được, phần NEEDS_JUDGE lấy nhãn chấm tay tuần 5 của TV1, TV2, TV3 (đủ 619 câu).
Câu chấm chồng bất đồng dùng nhãn đã phân xử (`outputs/human_w5/adjudicated_w5.jsonl`).

## Truy xuất (không phụ thuộc nhãn, đã chốt)

C3 và C4 dùng **cùng một ngữ cảnh** cho cả 308 câu (khác nhau ở prompt), nên Recall giống nhau.
Tính trên 287 câu có khoản vàng, top-5:

| Cấu hình | Recall@5 (ít nhất 1 khoản vàng) | Đủ mọi khoản vàng |
|---|---|---|
| C2 | 0,697 | 0,617 |
| C3 = C4 | 0,847 | 0,746 |

Recall@5 của C4 theo nhóm: A 143/146, **B 28/57**, C 26/32, D 25/27, E 13/15, F 8/10.

Nhóm B (bẫy hỏi đơn vị cũ) là điểm yếu rõ nhất của bộ truy xuất. Trong 29 câu B trượt, 13 câu lấy đúng văn bản nhưng sai khoản.
Nhiều câu B có khoản vàng là quy định chung (Luật 72/2025/QH15, Điều 51 bãi bỏ cấp huyện), không giống câu hỏi về mặt từ ngữ, nên truy xuất
kéo về các khoản sắp xếp xã cụ thể. Một phần các câu "trượt" này vẫn có ngữ cảnh đủ để trả lời; Recall theo khoản vàng là cận dưới.

## Ghép với nhãn ở C4

| Mô hình | Có khoản vàng: lỗi thời / tổng (PBER) | Không có khoản vàng: lỗi thời / tổng | Tỷ lệ câu lỗi thời do truy xuất trượt |
|---|---|---|---|
| Gemini | 12/243 (4,9%) | 2/44 (4,5%) | 2/14 |
| Qwen | 31/243 (12,8%) | 20/44 (45,5%) | 20/51 |
| Llama | 2/243 (0,8%) | 2/44 (4,5%) | 2/4 |
| Cộng | 45/729 (6,2%) | 24/132 (18,2%) | 24/69 (35%) |

"Lỗi thời" = STALE hoặc BLENDED (SR⁺, quy tắc R4).

Đọc: ở C4, **hai phần ba số câu lỗi thời xảy ra khi khoản đúng đã có trong ngữ cảnh** (mô hình bám trí nhớ cũ, trả lời RQ3), rõ nhất ở Qwen (PBER 12,8%).
Khi truy xuất trượt, Qwen lỗi thời 45% số câu, Gemini và Llama chỉ khoảng 5%. Số C3 chưa so được với C4 vì câu NEEDS_JUDGE ở C3 không chấm tay (C3 chỉ là kết quả phụ).
