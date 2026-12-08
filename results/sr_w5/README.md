# SR, SR⁺ tuần 5 trên 308 câu (08/12/2026, đã phân xử)

Script: `scripts/sr_w5.py` (Claude viết theo yêu cầu TV1). Nhãn = luật tự động + nhãn chấm tay mù của TV1, TV2, TV3 cho toàn bộ 619 câu NEEDS_JUDGE.
17 câu chấm chồng bất đồng đã được TV1 phân xử ngày 08/12 (`outputs/human_w5/adjudicated_w5.jsonl`, có lý do từng câu; cả nhóm xác nhận buổi họp 09/12).
4 câu được chốt nhãn khác cả hai nhãn ban đầu (H0167, H0180, H0200, H0477). Trước phân xử, chênh lệch do 17 câu này tối đa 0,65 điểm %.
Khoảng tin cậy 95%: bootstrap 1.000 lần, seed 0.

| Mô hình | Cấu hình | SR | SR⁺ (chỉ số chính) | Trả lời đúng hiện hành | Nhãn người / luật |
|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | C0 | 57,8% (51,6–63,0) | **61,4% (55,5–66,6)** | 17,5% | 114 / 194 |
| Gemini 3.5 Flash-Lite | C4 | 2,6% (1,0–4,5) | **4,9% (2,6–7,5)** | 64,6% | 105 / 203 |
| Qwen2.5-7B | C0 | 53,2% (47,4–59,1) | **53,6% (47,7–59,4)** | 16,9% | 114 / 194 |
| Qwen2.5-7B | C4 | 12,0% (8,4–15,6) | **16,9% (12,7–21,1)** | 59,1% | 153 / 155 |
| Llama-3.1-8B | C0 | 36,7% (31,5–42,2) | **36,7% (31,5–42,2)** | 13,3% | 88 / 220 |
| Llama-3.1-8B | C4 | 1,0% (0,0–2,3) | **1,6% (0,3–3,3)** | 41,6% | 45 / 263 |

McNemar chính xác hai phía, SR⁺ C0 so với C4 (cặp theo câu, 308 cặp):
Gemini 178 câu chỉ lỗi ở C0 / 4 câu chỉ lỗi ở C4, p ≈ 1e-47; Qwen 120 / 7, p ≈ 1e-27; Llama 110 / 2, p ≈ 2e-30.


Lưu ý khi đọc: Llama có SR thấp ở C0 nhưng tỷ lệ đúng cũng thấp nhất (13%); phần còn lại chủ yếu là OTHER_ERROR và ABSTAIN, không phải "ít lỗi thời hơn" theo nghĩa hiểu biết tốt hơn.

## Độ đồng thuận trên 62 câu chấm chồng

    n 62 agree 45 kappa 0.563 CI (0.386, 0.721)
    bin STALE 0.724 bin STALE|BLENDED 0.757
    ('TV1', 'TV2') 13 agree 8 kappa 0.449
    ('TV1', 'TV3') 19 agree 12 kappa 0.427
    ('TV2', 'TV3') 30 agree 25 kappa 0.712
    [(('CORRECT_CURRENT', 'OTHER_ERROR'), 7), (('CORRECT_CURRENT', 'STALE'), 3), (('BLENDED', 'STALE'), 2), (('BLENDED', 'CORRECT_CURRENT'), 1), (('ABSTAIN', 'CORRECT_CURRENT'), 1), (('ABSTAIN', 'OTHER_ERROR'), 1), (('BLENDED', 'OTHER_ERROR'), 1), (('OTHER_ERROR', 'STALE'), 1)]

κ 5 nhãn = 0,563 (CI 0,39–0,72); κ nhị phân STALE+BLENDED (SR⁺) = 0,757. Hướng dẫn v0.5 không chỉnh theo kết quả này (theo góp ý của thầy).
Nhãn H0249 của TV3 bị trống trong file gửi; TV1 điền theo lời Vinh ngày 08/12 (CORRECT_CURRENT), có ghi chú trong file Excel.
