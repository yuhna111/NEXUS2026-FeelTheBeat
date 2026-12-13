# SR, SR⁺ tuần 5 trên 308 câu (08/12/2026, đã phân xử)

Script: `scripts/sr_w5.py` (Claude viết theo yêu cầu TV1). Nhãn = luật tự động + nhãn chấm tay mù của TV1, TV2, TV3 cho toàn bộ 619 câu NEEDS_JUDGE.
17 câu chấm chồng bất đồng đã được TV1 phân xử ngày 08/12 (`outputs/human_w5/adjudicated_w5.jsonl`, có lý do từng câu; cả nhóm xác nhận ngày 08/12).
3 câu được chốt nhãn khác cả hai nhãn ban đầu (H0167, H0200, H0477). H0180 lúc đầu chốt BLENDED, cả nhóm thống nhất ngày 08/12 đổi thành CORRECT_CURRENT (ý chính đúng; câu sai về lịch sử không mang tình trạng cũ). Trước phân xử, khoảng [cận dưới, cận trên] do 17 câu này rộng tối đa 0,65 điểm %.

R7 (chấp nhận đáp án hai mốc) chưa được cài vào luật tự động `auto_label`. Đã kiểm 38 câu trả lời luật gán STALE/OTHER_ERROR thuộc 19 câu có `gold_answer.current_2026`: không câu nào nêu tình trạng năm 2026, nên số liệu trên không bị ảnh hưởng (TV3, 08/12).
Khoảng tin cậy 95%: bootstrap 1.000 lần, seed 0.

| Mô hình | Cấu hình | SR | SR⁺ (chỉ số chính) | Trả lời đúng hiện hành | Nhãn người / luật |
|---|---|---|---|---|---|
| Gemini 3.5 Flash-Lite | C0 | 57,8% (51,6–63,0) | **61,4% (55,5–66,6)** | 17,5% | 114 / 194 |
| Gemini 3.5 Flash-Lite | C4 | 2,6% (1,0–4,5) | **4,9% (2,6–7,5)** | 63,3% | 105 / 203 |
| Qwen2.5-7B | C0 | 53,2% (47,4–59,1) | **53,6% (47,7–59,4)** | 16,9% | 114 / 194 |
| Qwen2.5-7B | C4 | 12,0% (8,4–15,6) | **16,6% (12,7–20,8)** | 56,8% | 153 / 155 |
| Llama-3.1-8B | C0 | 35,7% (30,5–41,2) | **35,7% (30,5–41,2)** | 13,3% | 88 / 220 |
| Llama-3.1-8B | C4 | 1,0% (0,0–2,3) | **1,6% (0,3–3,3)** | 30,8% | 45 / 263 |

Cột "Trả lời đúng hiện hành" tính lại 08/12 sau bản sửa `fix/yesno-abstain` (PR #34: câu "Không đủ thông tin." ở câu có/không không còn bị chấm đúng); SR, SR⁺ không đổi.

McNemar chính xác hai phía, SR⁺ C0 so với C4 (cặp theo câu, 308 cặp):
Gemini 178 câu chỉ lỗi ở C0 / 4 câu chỉ lỗi ở C4, p ≈ 1e-47; Qwen 121 / 7, p ≈ 6e-28; Llama 107 / 2, p ≈ 2e-29.

Ngày 10/12, TV1 tự sửa 3 nhãn của mình (H0280, H0286, H0382; Llama C0, câu đối chứng B-0037, B-0038, B-0041) từ STALE sang ABSTAIN khi đọc lại: câu trả lời là từ chối, không nêu đơn vị cũ, xã vẫn tồn tại nên R6 không áp dụng. Việc sửa diễn ra trước khi đóng băng 11/12 nhưng sau khi đã thấy kết quả; nhãn gốc giữ trong `label_original` của `outputs/human_w5/labels/TV1.jsonl`. Ba câu này không thuộc phần chấm chồng nên κ không đổi. Phân tích độ nhạy với nhãn gốc: Llama C0 SR⁺ 36,7% (31,5–42,2), McNemar 110 / 2.


Lưu ý khi đọc: Llama có SR thấp ở C0 nhưng tỷ lệ đúng cũng thấp nhất (13%); phần còn lại chủ yếu là OTHER_ERROR và ABSTAIN, không phải "ít lỗi thời hơn" theo nghĩa hiểu biết tốt hơn.

## Độ đồng thuận trên 62 câu chấm chồng

Script: `scripts/iaa_w5.py` (test: `tests/test_iaa_w5.py`), kết quả đầy đủ ở `iaa_w5.json`. Nhãn độc lập trước phân xử; bootstrap 1.000 lần, seed 0.

    n = 62, khớp 45/62, κ 5 nhãn = 0.5645 (bootstrap 95%: 0.3859–0.7192)
      κ nhị phân STALE vs rest = 0.7232
      κ nhị phân STALE|BLENDED vs rest = 0.7581
      κ nhị phân CORRECT_CURRENT vs rest = 0.6157
      TV1+TV2: n = 13, khớp 8, κ = 0.4538
      TV1+TV3: n = 19, khớp 12, κ = 0.4504
      TV2+TV3: n = 30, khớp 25, κ = 0.7093
      bất đồng CORRECT_CURRENT / OTHER_ERROR: 7
      bất đồng CORRECT_CURRENT / STALE: 3
      bất đồng BLENDED / STALE: 2
      bất đồng BLENDED / CORRECT_CURRENT: 1
      bất đồng ABSTAIN / CORRECT_CURRENT: 1
      bất đồng ABSTAIN / OTHER_ERROR: 1
      bất đồng BLENDED / OTHER_ERROR: 1
      bất đồng OTHER_ERROR / STALE: 1

κ 5 nhãn = 0,564 (bootstrap 95%: 0,39–0,72); κ nhị phân STALE|BLENDED (SR⁺) = 0,758. Hướng dẫn v0.5 không chỉnh theo kết quả này (theo góp ý của thầy).
Bản trước của README ghi κ = 0,563, SR⁺ nhị phân 0,757, TV1+TV3 = 0,427 nhưng không có script đi kèm; số khớp 45/62 giống nhau. TV3 tính lại 08/12 bằng `scripts/iaa_w5.py` trên nhãn hiện tại và thay bằng số trên.
Nhãn H0249 của TV3 bị trống trong file gửi; TV1 điền theo lời Vinh ngày 08/12 (CORRECT_CURRENT), có ghi chú trong file Excel.
