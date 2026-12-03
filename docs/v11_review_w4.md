# Duyệt 527 câu ứng viên v1.1 (tuần 4)

- File duyệt: `Duyet_527_cau_v1.1.xlsx` (sinh từ `candidates_v1.1.jsonl` tại commit 7b6475c).
- Người duyệt (người thứ hai, không phải người sinh câu):
  - **TV3 (Tạ Quang Vinh)**, nhóm A–B (189 câu): 184 Đạt, 5 Sửa, 0 Bỏ.
  - **TV2 (Nguyễn An Huy)**, nhóm C–D (338 câu): 305 Đạt, 33 Sửa, 0 Bỏ; có dùng `scripts/precheck_v11_cd.py` để tự kiểm trước, quyết định Đạt/Sửa/Bỏ do người.
- Người sửa: TV1 (Trịnh Quốc Toản), sửa ở bộ sinh `qgen/build_v11_candidates.py` rồi sinh lại, không sửa tay file JSONL.

## Các lỗi người duyệt phát hiện và cách sửa

| Câu | Người phát hiện | Lỗi | Sửa trong bộ sinh |
|---|---|---|---|
| V11-A-0025, A-0034, A-0036, A-0045 | TV3 | Đáp án bỏ phần ghi trong ngoặc của NQ (huyện/quận cũ), gây mơ hồ khi trùng tên | `nq_old_list()`: lấy nguyên văn danh sách đơn vị cũ trong khoản NQ. Áp dụng cho cả 15 câu `commune_origin`; 11 câu còn lại chỉ đổi cách viết theo NQ ("các xã A, B và C"), không đổi nội dung |
| V11-B-0021 | TV3 | Hỏi "những thị trấn nào" với huyện không có thị trấn | Chỉ dùng mẫu này khi huyện có thị trấn theo dvhcvn (`town_districts()`, so không phân biệt "Thị trấn"/"Thị Trấn"); câu đổi thành "Huyện Minh Long (tỉnh Quảng Ngãi) hiện có bao nhiêu xã?" |
| V11-C-0135 … C-0151 (17 câu cùng tỉnh) | TV2 | Đáp án chỉ nêu 2 tỉnh cũ, thiếu đơn vị thứ ba cùng hợp nhất theo NQ 202 | `nq202_list()`: lấy nguyên văn danh sách tỉnh trong khoản NQ 202 |
| V11-C-0135 … C-0167 (mẫu câu thứ nhất) | TV2 | Hai cặp ngoặc liền nhau "(huyện X) (tỉnh Y cũ)" | Gộp thành "(huyện X, tỉnh Y cũ)" |
| V11-C-0152 … C-0167 (16 câu khác tỉnh) | TV2 | Chữ thường sau "Không." | Viết hoa |

Kiểm lại: 55/55 đoạn "sửa thành" của TV2 khớp nguyên văn câu hỏi hoặc đáp án mới; 4 câu A và câu B của TV3 khớp nội dung đề nghị (câu A theo nguyên văn NQ). Sinh lại cùng seed, ghim bộ v0.3 tại commit 41df41b (`qgen/fixtures/`), nên 478 câu còn lại giữ nguyên; tổng cộng 49 câu đổi (A 15, B 1, C 33). 527/527 hợp lệ `qa_schema`, 151 test đạt.

## Chưa xử lý

- 44 đáp án ghi "tỉnh Bắc Ninh" (19), "tỉnh Đồng Nai" (16), "tỉnh Quảng Ninh" (9) có thể đã lỗi thời so với `reference_date` 01/12/2026 do các thay đổi năm 2026 (cả hai người duyệt đều chấm Đạt). Chờ ý kiến mentor buổi 04/12 cùng khoảng 21 câu v0.3 tương tự.
- Vì vậy chưa đặt `verified = true` cho 527 câu.
