# Phân tích lỗi tuần 5: lỗi truy xuất và lỗi sinh (bản tạm, 07/12/2026)

Script: `scripts/error_analysis_w5.py` (Claude viết script theo yêu cầu của TV1; không gán nhãn nào bằng AI).
Nhãn: dùng `auto_label` khi luật chấm được, phần NEEDS_JUDGE lấy nhãn chấm tay tuần 5. **Tạm thời mới có nhãn tay của TV1**, nên câu
thuộc lô TV2, TV3 ghi PENDING và bị loại khỏi phần tính nhãn. Chạy lại script khi đủ ba lô; số dưới đây sẽ đổi.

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

## Ghép với nhãn ở C4 (tạm, chỉ phần đã có nhãn)

| Mô hình | Có khoản vàng: lỗi thời / tổng (PBER) | Không có khoản vàng: lỗi thời / tổng | Tỷ lệ lỗi thời do truy xuất trượt |
|---|---|---|---|
| Gemini | 12/186 (6,5%) | 2/41 (4,9%) | 2/14 |
| Qwen | 24/168 (14,3%) | 13/30 (43,3%) | 13/37 |
| Llama | 0/215 | 0/40 | – |
| Cộng | 36/569 (6,3%) | 15/111 (13,5%) | 15/51 (29%) |

"Lỗi thời" = STALE hoặc BLENDED (SR⁺, quy tắc R4). Còn 181 câu trả lời C4 chờ nhãn của TV2, TV3.

Đọc tạm: ở C4 phần lớn câu lỗi thời xảy ra **khi khoản đúng đã có trong ngữ cảnh** (lỗi sinh / bám trí nhớ cũ), nhất là Qwen (PBER 14%).
Khi truy xuất trượt, Qwen lỗi thời gần một nửa số câu. Số C3 chưa so được với C4 vì câu NEEDS_JUDGE ở C3 không chấm tay (theo góp ý của thầy, C3 chỉ là kết quả phụ).
