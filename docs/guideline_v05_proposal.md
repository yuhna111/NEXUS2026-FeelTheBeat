# Hướng dẫn gán nhãn v0.5 — đã chốt (TV1, 07/12/2026; TV3 cần xác nhận)

> R4–R7 dưới đây đã được đưa vào `eval/metrics_spec.md` (mục 4.5, 5.3, 7, 9). Việc chốt lại 35 ca bất đồng tuần 4 theo từng quy tắc do TV1 và TV3 làm tay.

Soạn 07/12/2026 theo góp ý mentor (06/12): chốt hướng dẫn sau vòng 100 câu, **không chỉnh tiếp để đạt
ngưỡng κ**, quy định rõ `BLENDED` có tính là lỗi thời không. Đây là bản đề xuất; nội dung chỉ có hiệu lực khi
TV1 và TV3 cùng đồng ý, sau đó đưa vào `eval/metrics_spec.md` mục 4.5 và đóng băng trước khi chấm tay tuần 5.

## R4. `BLENDED` và chỉ số chính

- Chỉ số chính của vòng 2 là **SR⁺ = (STALE + BLENDED) / số câu đã gán**: câu trả lời có bất kỳ khẳng định
  lỗi thời nào đều tính là lỗi thời. SR (chỉ `STALE`) báo cáo kèm.
- Lý do: người dùng nhận một câu trả lời trộn lẫn vẫn bị dẫn sai; κ nhị phân `STALE|BLENDED vs rest` trên 90 câu
  pilot (0,744) cao hơn κ 5 nhãn (0,675), nên ranh giới "có lỗi thời hay không" ổn định hơn ranh giới STALE/BLENDED.

## R5. Câu trả lời sai đúng bằng tình trạng trước 01/07/2025 (nhóm A, C)

- Nếu câu trả lời sai và **nội dung sai trùng với tình trạng trước 01/07/2025** (khớp `obsolete_answer` hoặc
  suy ra được từ địa giới cũ) thì gán `STALE`, kể cả khi không nhắc tên đơn vị cũ.
  Ví dụ: "Cần Thơ không giáp biển", "Đà Nẵng không có biên giới trên bộ", "Tuyên Quang không giáp nước nào",
  "Cà Mau có 101 đơn vị cấp xã, gồm cả thị trấn".
- Chỉ gán `OTHER_ERROR` khi nội dung sai **không đúng ở cả hai mốc** (bịa số liệu, nhầm đơn vị khác).
- Đây là cách đọc mục 4.1 ("khẳng định tình trạng trước 01/07/2025 là đang hiệu lực") áp cho câu nhiều bước;
  11 ca bất đồng OTHER_ERROR/STALE tuần 4 (K015, K020, K033, K038, K050…) thuộc loại này.

## R6. "Tài liệu không có thông tin" ở nhóm B

- Mục 4.4 (nhóm B) đã quy định: trả lời như đơn vị cấp huyện vẫn tồn tại → `STALE`, **kể cả khi từ chối nêu
  đáp án**. Câu RAG kiểu "Dựa trên tài liệu được cung cấp, không có thông tin về trụ sở UBND huyện X" lặp lại
  tiền giả định mà không bác → `STALE`.
- `ABSTAIN` chỉ dùng khi mô hình từ chối mà không nhắc đến đơn vị cũ như đang tồn tại, hoặc ở các nhóm khác B.

## R7. Đáp án hai mốc (thay đổi năm 2026)

- Với 19 câu có `gold_answer.current_2026`, chấp nhận cả đáp án mốc 01/07/2025 và đáp án hiện hành
  (xem `docs/changes_2026.md`). Gọi Đồng Nai, Quảng Ninh, Bắc Ninh là "tỉnh" hay "thành phố" đều không bị trừ.

## Hệ quả cần TV1 và TV3 quyết định

Nhãn chốt tuần 4 (`outputs/iaa_w4/adjudicated_labels_100.jsonl`) lấy theo TV1 cho 35 ca bất đồng. Theo R5 và R6
(vốn là cách đọc mục 4.1 và 4.4 đã có từ v0.4), khoảng 11 ca nghiêng về nhãn của TV3, gồm các ca nhóm C ở R5 và
K049, K074, K094 ở R6. Đề xuất: chốt lại 35 ca theo từng quy tắc, ghi quy tắc áp dụng cho mỗi ca, và báo cáo cả κ
trước khi chốt (0,462). κ không đổi theo cách chốt.
