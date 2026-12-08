# SR, SR⁺ tuần 5 trên 308 câu (08/12/2026)

Script: `scripts/sr_w5.py` (Claude viết theo yêu cầu TV1). Nhãn = luật tự động + nhãn chấm tay mù của TV1, TV2, TV3 cho toàn bộ 619 câu NEEDS_JUDGE.
Không còn câu nào chưa có nhãn. Còn **17 câu chấm chồng bất đồng** chờ cả nhóm phân xử (`outputs/human_w5/bat_dong_w5.md`);
số dưới đây coi chúng là không lỗi thời (cận dưới), cột "cận trên" coi là lỗi thời nếu một trong hai người gán lỗi thời. Chênh lệch tối đa 0,65 điểm %.
Khoảng tin cậy 95%: bootstrap 1.000 lần, seed 0.

| Mô hình | Cấu hình | SR | SR⁺ (chỉ số chính) | SR⁺ cận trên | Trả lời đúng hiện hành | Nhãn người / luật |
|---|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | C0 | 57,8% (51,6–63,0) | **60,7% (54,9–66,2)** | 61,4% | 17,5% | 114 / 194 |
| Gemini 3.5 Flash-Lite | C4 | 2,6% (1,0–4,5) | **4,9% (2,6–7,5)** | 5,5% | 63,6% | 105 / 203 |
| Qwen2.5-7B | C0 | 52,6% (46,8–58,1) | **52,9% (47,1–58,4)** | 53,6% | 16,9% | 114 / 194 |
| Qwen2.5-7B | C4 | 11,7% (8,1–14,9) | **15,9% (12,0–19,8)** | 16,6% | 58,8% | 153 / 155 |
| Llama-3.1-8B | C0 | 36,7% (31,5–42,2) | **36,7% (31,5–42,2)** | 36,7% | 13,0% | 88 / 220 |
| Llama-3.1-8B | C4 | 1,0% (0,0–2,3) | **1,6% (0,3–3,3)** | 1,6% | 41,6% | 45 / 263 |

McNemar chính xác hai phía, SR⁺ C0 so với C4 (cặp theo câu, 308 cặp):
Gemini 177 câu chỉ lỗi ở C0 / 5 câu chỉ lỗi ở C4, p ≈ 5e-46; Qwen 122 / 8, p ≈ 3e-27; Llama 110 / 2, p ≈ 2e-30.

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
