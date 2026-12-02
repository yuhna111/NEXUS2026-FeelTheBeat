# TV1 kiểm chéo 30 câu pilot `P-V-*` (TV3 soạn)

- **Ngày:** 30/11/2026 · **Người kiểm:** TV1 (có dùng AI hỗ trợ đối chiếu, sẽ khai báo) · **Bản kiểm:** `main` @ `48ec464`, file `data/benchmark/pilot_80_v0.3.jsonl`
- **Cách kiểm:** đọc từng câu; đối chiếu đáp án với nguyên văn khoản vàng trong `data/parsed/`; dò đơn vị cấp xã cũ của từng huyện, thị xã, thành phố trong câu qua danh mục ĐVHC 01/03/2025 của TCTK (bộ dữ liệu dvhcvn) và `commune_lineage.csv`; đối chiếu trung tâm hành chính với `entity_map_63_34_v1.csv`; chạy `auto_label` trên đáp án vàng và đáp án lỗi thời; tra web cho văn bản ngoài kho.

## 1. Kết luận

- **23/30 câu đạt nguyên trạng.** 38/38 khoản vàng có trong kho và chứa đúng ý chính của đáp án; 29/30 đáp án vàng được `auto_label` chấm `CORRECT_CURRENT` (22) hoặc `NEEDS_JUDGE` (7 câu tự luận), câu còn lại là B07 (mục 2); 27/27 đáp án lỗi thời có nội dung được chấm `STALE` (26) hoặc `NEEDS_JUDGE` (A07).
- **7 câu cần sửa nhỏ**, không câu nào sai ý chính: A07, B07, C01 (mục 2); B06, D03, D04, D05 (mục 3).
- **Ý chính của cả 30 câu đúng** với NQ 202/2025/QH15, Luật 72/2025/QH15 và các NQ cấp xã.
- Đề xuất: TV3 xem và sửa 7 câu (hoặc đồng ý để TV1 sửa thay như tuần 3), sau đó đặt `verified = true` cho 30/30 câu `P-V-*` khi đóng băng v1.0 (02/12).

## 2. Câu cần sửa (ảnh hưởng đáp án vàng hoặc căn cứ)

| ID | Vấn đề | Đề xuất |
|---|---|---|
| A07 | `evidence` ghi văn bản thành lập TP Huế trực thuộc trung ương là "NQ 1314/NQ-UBTVQH15". NQ 1314/NQ-UBTVQH15 (30/11/2024) là nghị quyết sắp xếp ĐVHC cấp huyện, cấp xã của TP Huế. Văn bản thành lập TP Huế trực thuộc trung ương là **Nghị quyết 175/2024/QH15** của Quốc hội, thông qua 30/11/2024, hiệu lực từ 01/01/2025 (Điều 2). | Sửa mục `evidence` thứ hai thành "NQ 175/2024/QH15 (thành lập TP Huế trực thuộc trung ương), hiệu lực 01/01/2025", `in_corpus: false`, thêm `source_url`. Đáp án giữ nguyên. Nguồn: [lsvn.vn](https://lsvn.vn/thanh-pho-hue-tro-thanh-thanh-pho-truc-thuoc-trung-uong-a152076.html), [daibieunhandan.vn](https://daibieunhandan.vn/print/10353744.html). |
| B07 | Đáp án vàng có cả ghi chú của người soạn: "Trung Quốc. (Tiền giả định đúng: Quảng Ninh là tỉnh giữ nguyên.)". Câu là đối chứng nên cụm "giữ nguyên" trong ghi chú làm `auto_label` chấm chính đáp án vàng là `OTHER_ERROR`. Chỉ "Trung Quốc." thì được chấm `CORRECT_CURRENT`. Đáp án vàng còn được đưa vào prompt giám khảo, nên ghi chú có thể làm giám khảo hiểu sai. | `gold_answer.text` = "Trung Quốc."; chuyển ghi chú sang `verification_note`. |
| C01 | Đáp án: "khu vực Quy Nhơn cũ nay là các phường thuộc tỉnh Gia Lai và là nơi đặt trung tâm hành chính của tỉnh". TP Quy Nhơn cũ (17 đơn vị) nay thuộc 5 phường (Quy Nhơn, Quy Nhơn Đông, Quy Nhơn Tây, Quy Nhơn Nam, Quy Nhơn Bắc; NQ 1664 khoản 102 - 106) **và xã Nhơn Châu** (khoản 127, không sắp xếp). Trung tâm hành chính: căn cứ của nhóm (NQ 60-NQ/TW, danh sách kèm theo) chỉ ghi "khu vực tỉnh Bình Định cũ". Cùng dạng lỗi chi tiết phụ với C-0001 (Vũng Tàu, xã Long Sơn) tuần trước. | "... khu vực Quy Nhơn cũ nay gồm 5 phường Quy Nhơn, Quy Nhơn Đông, Quy Nhơn Tây, Quy Nhơn Nam, Quy Nhơn Bắc và xã Nhơn Châu; trung tâm hành chính tỉnh đặt tại khu vực tỉnh Bình Định cũ." Thêm `evidence` NQ 1664 khoản 102 và NQ 60-NQ/TW (`in_corpus: false`). |

## 3. Câu cần sửa nhỏ (không ảnh hưởng chấm đáp án vàng)

| ID | Vấn đề | Đề xuất |
|---|---|---|
| B06 | Đáp án lỗi thời ghi thị xã Sơn Tây có "15 đơn vị (9 phường, 6 xã)". Theo danh mục 01/03/2025, ngay trước 01/07/2025 Sơn Tây có **13 đơn vị (7 phường, 6 xã)**; con số 15 là trước đợt sắp xếp cấp xã 2023 - 2025. Spec mục 4.5 lấy mốc "ngay trước 01/07/2025". `obsolete_entities` chỉ có "thị xã Sơn Tây" nên điểm số không đổi. | Sửa `obsolete_answer.text` thành "Thị xã Sơn Tây có 13 đơn vị hành chính (7 phường và 6 xã)." |
| D03 | Đáp án: trung tâm hành chính tỉnh Quảng Trị mới "đặt tại khu vực Đồng Hới cũ". Căn cứ của nhóm chỉ ghi "khu vực tỉnh Quảng Bình cũ"; ghi chú của câu cũng nói phần này chưa có căn cứ. | Hoặc viết "đặt tại khu vực tỉnh Quảng Bình cũ" theo NQ 60-NQ/TW, hoặc giữ "Đồng Hới" và thêm nguồn chính thức của tỉnh. Thêm `evidence` NQ 60-NQ/TW (`in_corpus: false`). Alias "Đồng Hới" cũng có trong đáp án lỗi thời ("tỉnh lỵ Đồng Hới"); hiện `auto_label` vẫn chấm đúng `STALE` nhờ `obsolete_entities`, nhưng nên bỏ alias này nếu đổi cách viết. |
| D04 | Trung tâm hành chính tỉnh Lào Cai mới là ý chính của câu, nhưng `evidence` chỉ có NQ 202 khoản 2 (không nêu trung tâm) và `gold_clause_ids` là `TODO_VERIFY_CLAUSE`. Đáp án ghi "khu vực TP Yên Bái cũ"; căn cứ của nhóm ghi "khu vực tỉnh Yên Bái cũ". | Thêm `evidence` NQ 60-NQ/TW, danh sách kèm theo (`in_corpus: false`); viết "khu vực tỉnh Yên Bái cũ" hoặc thêm nguồn cho mức TP. |
| D05 | Như D04: đáp án "khu vực TP Bắc Giang cũ", căn cứ ghi "khu vực tỉnh Bắc Giang cũ"; `evidence` chưa có văn bản nêu trung tâm hành chính. | Như D04. |

## 4. Câu đạt nguyên trạng (23)

A01, A02, A03, A04, A05, A06, A08, B01, B02, B03, B04, B05, B08, C02, C03, C04, C05, C06, C07, D01, D02, D06, D07.

Ghi chú khi kiểm:

- Số đơn vị cũ trong đáp án lỗi thời khớp danh mục 01/03/2025: quận Hoàn Kiếm 18 phường (B04), TP Thủ Đức 34 phường (B03), huyện Cần Giờ 6 xã và 1 thị trấn (B02), huyện Mèo Vạc 17 xã và 1 thị trấn (B05, đáp án ghi "khoảng 18 xã và thị trấn").
- B02, B03: khu vực huyện Cần Giờ cũ nay đều là xã (Cần Giờ, Bình Khánh, An Thới Đông, Thạnh An), TP Thủ Đức cũ nay đều là phường, khớp cách viết của đáp án.
- D06: hiệu lực 01/01/2025 của TP Huế trực thuộc trung ương khớp NQ 175/2024/QH15 (xem A07).
- A08, B07, C06: `gold_clause_ids` là `TODO_VERIFY_CLAUSE` vì đáp án không nằm trong một khoản nào của kho (tổng từ 34 NQ cấp xã; biên giới, vị trí địa lý là kiến thức nền). Giữ nguyên, loại khỏi mẫu số Recall@k như quy ước hiện tại.
- C04: alias "Bình Thuận" là tên tỉnh cũ (cùng dạng C-0013..C-0017 tuần trước). Đã thử câu trả lời lỗi thời "Không... chỉ tỉnh Bình Thuận lân cận mới giáp biển": `auto_label` vẫn chấm `STALE`, nên không bắt buộc sửa; có thể bỏ alias cho chắc.

## 5. Việc tiếp theo

- [x] TV3 xem mục 2 và 3, sửa hoặc đồng ý để TV1 sửa thay (tạo lại `pilot_80_v0.3.jsonl`, chạy `python -m eval.qa_schema`).
- [x] Báo TV2 chạy lại các câu đổi câu hỏi hoặc đáp án trước 02/12 (A07, B07, C01, D03 - D05 chỉ đổi đáp án, căn cứ; câu hỏi không đổi nên đầu ra mô hình vẫn dùng được, chỉ cần chấm lại).
- [x] Đặt `verified = true` cho 30 câu `P-V-*` khi đóng băng v1.0, sau khi TV3 kiểm 50 câu `P-T-*` của TV1.

## 6. Phản hồi & cập nhật của TV3 (02/12/2026)

TV3 đã đối chiếu lại toàn bộ 7 góp ý ở mục 2–3 (cùng ghi chú alias ở `P-V-C04`), đồng ý 100% và đã áp dụng đồng bộ vào `data/benchmark/pilot_30_vinh.jsonl`, `data/benchmark/pilot_80_v0.3.jsonl` và `data/benchmark/benchmark_v0.3.jsonl` qua `scripts/merge_benchmark_v03.py`:

- **P-V-A07:** Sửa `evidence` thành `NQ 175/2024/QH15` (thông qua 30/11/2024, hiệu lực 01/01/2025, `in_corpus: false`), thêm `source_url`.
- **P-V-B07:** Rút gọn `gold_answer.text` thành `"Trung Quốc."`, chuyển ghi chú tiền giả định đúng sang `verification_note` (`auto_label` giờ chấm `CORRECT_CURRENT`).
- **P-V-C01:** Bổ sung đủ 5 phường Quy Nhơn + **xã Nhơn Châu** (`NQ 1664/NQ-UBTVQH15`), ghi trung tâm hành chính theo `NQ 60-NQ/TW` (*"khu vực tỉnh Bình Định cũ"*) và bổ sung `evidence` `NQ 60-NQ/TW`.
- **P-V-B06:** Sửa `obsolete_answer.text` thị xã Sơn Tây thành **13 đơn vị hành chính (7 phường và 6 xã)** theo mốc ngay trước 01/07/2025.
- **P-V-D03, P-V-D04, P-V-D05:** Thống nhất ghi *"khu vực tỉnh Quảng Bình / Yên Bái / Bắc Giang cũ"*, thêm `evidence` `NQ 60-NQ/TW` (`in_corpus: false`); bỏ alias `"Đồng Hới"` ở `P-V-D03`.
- **P-V-C04:** Bỏ alias tên tỉnh cũ `"Bình Thuận"` theo ghi chú mục 4.
- **Trạng thái `verified`:** Toàn bộ **30/30 câu `P-V-*`** đã đặt `verified = true` (tổng bộ `benchmark_v0.3.jsonl` đạt **307/308 `verified = true`**, chỉ còn duy nhất `P-T-D05` chờ TV1 sửa tên cơ quan chủ quản `sapnhap.bando.com.vn` trước khi gắn tag `v1.0`). Không câu nào thay đổi `question` nên đầu ra của TV2 vẫn dùng nguyên vẹn.
