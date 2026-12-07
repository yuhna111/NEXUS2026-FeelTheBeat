# Thay đổi đơn vị hành chính năm 2026 và cách xử lý trong bộ đánh giá

Cập nhật 07/12/2026 (TV1). Phạm vi vòng 2 giữ mốc **01/07/2025** theo góp ý của mentor ngày 06/12/2026.
Kho văn bản `data/parsed/` vẫn là bộ văn bản năm 2025, cùng mốc với đáp án vàng, nên các cấu hình RAG
không bị chấm sai oan.

## Ba thay đổi đã đối chiếu

| Địa phương | Văn bản | Hiệu lực | Nội dung liên quan đến bộ câu hỏi | Nguồn đã đối chiếu |
|---|---|---|---|---|
| Đồng Nai | NQ 30/2026/QH16 (Quốc hội, 24/04/2026) | 30/04/2026 | Tỉnh Đồng Nai thành thành phố Đồng Nai trực thuộc trung ương, giữ nguyên diện tích, dân số | Kế hoạch của UBND thành phố Đồng Nai trên dongnai.gov.vn (trích "Căn cứ Nghị quyết số 30/2026/QH16 ngày 24 tháng 4 năm 2026"); Báo Nhân Dân |
| Đồng Nai | NQ 237/NQ-UBTVQH16 (14/04/2026) | 30/04/2026 | Thành lập 10 phường trên cơ sở 10 xã; sau đó 95 ĐVHC cấp xã gồm 33 phường, 62 xã | Toàn văn trên LuatVietnam; Tạp chí Công Thương |
| Quảng Ninh | NQ 36/2026/QH16 (24/08/2026) | 01/09/2026 | Tỉnh Quảng Ninh thành thành phố Quảng Ninh trực thuộc trung ương; NQ 202/NQ-CP (27/07/2026) của Chính phủ thông qua hồ sơ Đề án | NQ 202/NQ-CP trên datafiles.chinhphu.vn; số hiệu NQ 36/2026/QH16 theo báo chí (chưa tìm được văn bản gốc) |
| Bắc Ninh | NQ 39/2026/QH16 (24/08/2026) | 20/09/2026 | Tỉnh Bắc Ninh thành thành phố Bắc Ninh trực thuộc trung ương; NQ 205/NQ-CP (01/08/2026) thông qua hồ sơ Đề án | NQ 205/NQ-CP trên datafiles.chinhphu.vn; số hiệu NQ 39/2026/QH16 theo Báo Đại Đoàn Kết, Hệ thống Pháp luật |
| Bắc Ninh | NQ 388/NQ-UBTVQH16 | 20/09/2026 | Thành lập 12 phường trên cơ sở 12 xã; sau đó 99 ĐVHC cấp xã gồm 45 phường, 54 xã | TTXVN/Vietnam+, VOV |

Từ 20/09/2026 cả nước có 34 đơn vị hành chính cấp tỉnh: 25 tỉnh và 9 thành phố trực thuộc trung ương
(Hà Nội, TP. Hồ Chí Minh, Hải Phòng, Đà Nẵng, Cần Thơ, Huế, Đồng Nai, Quảng Ninh, Bắc Ninh).

**Đính chính:** ghi chú trước đây gắn TP Bắc Ninh với NQ 388; NQ 388/NQ-UBTVQH16 chỉ thành lập 12 phường,
còn thành phố Bắc Ninh do NQ 39/2026/QH16 thành lập.

## Cách xử lý trong `benchmark_v0.3.jsonl`

- `gold_answer.text` giữ nguyên đáp án mốc 01/07/2025.
- 19 câu có đáp án nói về tình trạng hiện nay của ba địa phương trên được thêm
  `gold_answer.current_2026 = {text, as_of: "2026-12-01", changes}` (`scripts/add_current_2026.py`, viết tay từng câu;
  phần lịch sử như "hợp nhất thành tỉnh Bắc Ninh năm 2025" giữ nguyên).
- Khi chấm, **chấp nhận cả hai** đáp án. File chấm tay tuần 5 (`outputs/human_w5/`) in cả hai trong cột Đáp án vàng.
- Bộ chấm luật tự động không đổi: các câu này chấm theo tên thực thể (Đồng Nai, Bắc Ninh…) hoặc tổng số ĐVHC
  cấp xã (95, 99), vốn giống nhau ở cả hai mốc.
- 8 câu khác có nhắc ba địa phương nhưng đáp án gắn rõ với năm 2025 hoặc chỉ dùng tên làm thực thể giáp ranh
  (P-T-A14, P-V-B07, A-0044, A-0067, A-0102, C-0015, C-0021, D-0022) nên không cần thêm.
- Bộ ứng viên v1.1 (44 câu ghi "tỉnh Bắc Ninh/Đồng Nai/Quảng Ninh") là kết quả thăm dò, chưa xử lý cho vòng 2.
