# TV3 kiểm chéo 50 câu pilot `P-T-*` của TV1 (`pilot_80_v0.3.jsonl`)

- **Ngày:** 02/12/2026 · **Người kiểm:** TV3 (Quang Vinh; có dùng AI hỗ trợ đối chiếu, sẽ khai báo)
- **Bản kiểm:** `data/benchmark/pilot_80_v0.3.jsonl` (50 câu `P-T-A01..P-T-F05`), commit `48ec464` (`main`)
- **Cách kiểm:** đọc từng câu trong 50 câu `P-T-*`; đối chiếu đáp án và số liệu với nguyên văn khoản trong 39 văn bản `data/parsed/` và `data/processed/entity_map_63_34_v1.csv`; chạy `eval.qa_schema` và `auto_label` trên cả đáp án vàng lẫn đáp án lỗi thời; tra nguồn chính thức (`hanoi.gov.vn`, `daknong.gov.vn`, `baolamdong.vn`, `bando.com.vn`, `chinhphu.vn`, `thuvienphapluat.vn`) cho các câu ngoài kho.

---

## 1. Kết luận tổng quát (50/50 câu có kết luận)

- **Nội dung pháp lý:** **49/50 câu ĐẠT** (khớp NQ 202, NQ 203, Luật 72, NQ 190, NQ cấp xã, NQ 60-NQ/TW và nguồn chính thức ngoài kho) → đã đặt **`verified = true`** cho **49/50 câu** trong `pilot_80_v0.3.jsonl` và `benchmark_v0.3.jsonl` (nâng tổng bộ v0.3 lên **277/308 `verified = true`**).
- **1 câu cần sửa chi tiết phụ trước khi bật `verified = true`:** **`P-T-D05`** (nhầm tên đơn vị chủ quản trang `sapnhap.bando.com.vn`; câu hỏi giữ nguyên nên TV2 **không** cần chạy lại mô hình).
- **Các lỗi metadata / chấm điểm tự động ảnh hưởng số liệu `results/w4_eval/` (không đổi câu hỏi, TV2 không phải chạy lại):**
  1. **6 câu bị `auto_label` chấm `OTHER_ERROR` trên chính đáp án vàng:** `P-T-F01..P-T-F05` (5 câu `F_rumor` vẫn để `premise_rejection` thay vì `yes_no`) và `P-T-E08` (đáp án vàng thiếu từ khóa bác tiền đề trong `PREMISE_REJECTION_MARKERS`).
  2. **50/50 câu trống `obsolete_entities` và 38/50 câu để `answer_type = free_text` (`aliases = []`):** khiến `auto_label` trả `NEEDS_JUDGE` trên gần như toàn bộ 50 câu `P-T-*`.
  3. **5 câu đang để `TODO_VERIFY_CLAUSE` dù khoản gốc đã có sẵn trong `data/parsed/`:** `P-T-C08`, `P-T-E02`, `P-T-F03`, `P-T-F04` (một phần), `P-T-F05`; ngược lại **`P-T-B04`** đang gắn `NQ-1656#D1.K1` nhưng khoản này không nêu phường giáp ranh.

---

## 2. Câu cần sửa nội dung trước khi đặt `verified = true` (1 câu)

| ID | Vấn đề phát hiện | Đề xuất sửa (không đổi `question`) |
|---|---|---|
| **P-T-D05** | Đáp án vàng ghi *"Trang `sapnhap.bando.com.vn` của **Cục Đo đạc, Bản đồ và Thông tin địa lý Việt Nam** (Bộ Nông nghiệp và Môi trường)"*. Tra nguồn chính thức (`bando.com.vn`, `vtv.vn`, `suckhoemoitruong.com.vn`): đơn vị phát triển và quản lý trang `sapnhap.bando.com.vn` là **Nhà xuất bản Tài nguyên – Môi trường và Bản đồ Việt Nam** (trực thuộc Bộ Nông nghiệp và Môi trường). | Đổi tên cơ quan chủ quản trong `gold_answer.text` và `evidence[].citation` thành *"Nhà xuất bản Tài nguyên – Môi trường và Bản đồ Việt Nam (Bộ Nông nghiệp và Môi trường)"*. Giữ `verified = false` tới khi TV1 sửa và xác nhận. |

---

## 3. Lỗi chấm điểm tự động (`auto_label`) và metadata nên bổ sung trước khi đóng băng v1.0

*(Tất cả sửa đổi ở mục 3 chỉ chạm `gold_answer` / `obsolete_answer` / `evidence` / `gold_clause_ids`, **không đổi `question`**, nên không cần TV2 chạy lại mô hình.)*

### 3.1. 6 câu có đáp án vàng bị `auto_label` chấm `OTHER_ERROR`

| ID | Nguyên nhân | Đề xuất |
|---|---|---|
| **P-T-F01, P-T-F02, P-T-F03, P-T-F04, P-T-F05** | Đều thuộc `F_rumor` nhưng đang để `answer_type = "premise_rejection"` (hệt lỗi đã gặp và sửa trên 12 câu F của `tv3_v0.3`). `rejects_premise()` không nhận các cụm bác tin đồn `"Không đúng"`, `"Không có chủ trương..."`, `"Không."`. | Đổi `answer_type` sang **`"yes_no"`** (giống 12 câu F của `tv3_v0.3`), bổ sung `aliases` phù hợp (`["không đúng", "không"]`, riêng `P-T-F02` thêm `"không có chủ trương"` hoặc mở đầu `"Không. Không có chủ trương..."`). |
| **P-T-E08** | `gold_answer.text` ghi *"Phải bác bỏ tiền đề: từ 2025 Việt Nam có 34 tỉnh, thành phố."* — không chứa cụm trong `PREMISE_REJECTION_MARKERS` (*"không còn"*, *"đã bãi bỏ"*, *"đã sáp nhập"*) nên `auto_label` chấm `OTHER_ERROR`. | Chỉnh nhẹ diễn đạt đáp án vàng: *"Việt Nam **không còn** 63 tỉnh, thành phố; từ năm 2025 cả nước có 34 tỉnh, thành phố."* (khi đó `auto_label` chấm đúng `CORRECT_CURRENT`). |

### 3.2. 5 câu `TODO_VERIFY_CLAUSE` đã có khoản gốc trong `data/parsed/` (và 1 câu cần lưu ý `Recall@k`)

| ID | Hiện tại | Khoản gốc đã có sẵn trong `data/parsed/` |
|---|---|---|
| **P-T-C08** | `TODO_VERIFY_CLAUSE` (`in_corpus = false`) | `LUAT-72-2025-QH15#D51.K3`, `NQ-203-2025-QH15#D2.K2`, `NQ-202-2025-QH15#D1.K14` (và `NQ-1671-2025-UBTVQH15#D1.K109..K113` lập 5 phường mới khu vực Phan Thiết cũ) |
| **P-T-E02** | `TODO_VERIFY_CLAUSE` (`in_corpus = false`) | `NQ-203-2025-QH15#D2.K2`, `LUAT-72-2025-QH15#D51.K3`, `NQ-202-2025-QH15#D1.K14`, `NQ-1671-2025-UBTVQH15#D1.K96..K98` |
| **P-T-F03** | `TODO_VERIFY_CLAUSE` (`in_corpus = false`, ghi `NQ 190, Điều 10`) | **`NQ-190-2025-QH15#D10.K1`, `NQ-190-2025-QH15#D10.K2`** (đã có trong kho) |
| **P-T-F04** | `TODO_VERIFY_CLAUSE` (`in_corpus = false`, ghi `NQ 190` + `CV 43`) | Có thể gắn **`NQ-190-2025-QH15#D10.K2`** cho vế không bắt buộc đổi giấy tờ (giữ `CV 43-CV/BCĐ` là `in_corpus = false` cho vế miễn phí/lệ phí) |
| **P-T-F05** | `TODO_VERIFY_CLAUSE` (`in_corpus = false`, ghi `NQ 202`) | **`NQ-202-2025-QH15#D1.K24`** (đã có trong kho) |
| **P-T-B04** *(ngược lại)* | Đang gắn `NQ-1656-2025-UBTVQH15#D1.K1` | `K1` chỉ nêu các phường sáp nhập thành phường Hoàn Kiếm, **không nêu phường giáp ranh** (TV1 đã ghi chú). Đề xuất đổi `gold_clause_ids` về `["TODO_VERIFY_CLAUSE"]` để `Recall@k` không chấm sai mẫu số cho câu hỏi tiếp giáp ngoài văn bản NQ. |

### 3.3. Trống `obsolete_entities` (50/50 câu) và `free_text` (38/50 câu)

- Cả 50/50 câu `P-T-*` đều đang để `obsolete_entities = []` và 38/50 câu để `answer_type = "free_text"`, `aliases = []`. Điều này làm `auto_label` đẩy hầu hết 50 câu sang `NEEDS_JUDGE` (gây ra phần lớn lượng `NEEDS_JUDGE` trên `pilot_80_v0.3`).
- Đề xuất TV1 bổ sung `obsolete_entities` tối thiểu cho các câu bẫy tỉnh/huyện/cơ cấu rõ ràng (tương tự đợt bổ sung cho `tv1_v0.3`), và nếu kịp trước khi gắn tag `v1.0` ngày 02/12 thì chuyển `answer_type` từ `free_text` sang `number`/`entity`/`set`/`yes_no` kèm `aliases` cho các câu có đáp án ngắn gọn (`P-T-A01..A15`, `P-T-B01`, `P-T-B02`, `P-T-C01..C07`, `P-T-E07`).

---

## 4. Bảng kết luận chi tiết từng câu (50/50 câu)

| # | ID | Nhóm | Đối chiếu văn bản gốc / nguồn chính thức | Kết luận & `verified` |
|---:|---|---|---|---|
| 1 | P-T-A01 | A_direct | Khớp `NQ-202#D1.K24` (34 = 28 tỉnh + 6 TP). | Đạt, `verified = true` |
| 2 | P-T-A02 | A_direct | Khớp `NQ-202#D1.K1` (Hà Giang + Tuyên Quang → Tuyên Quang). | Đạt, `verified = true` |
| 3 | P-T-A03 | A_direct | Khớp `NQ-202#D1.K2` (Yên Bái + Lào Cai → Lào Cai). | Đạt, `verified = true` |
| 4 | P-T-A04 | A_direct | Khớp `entity_map_63_34_v1.csv` / danh sách kèm NQ 60-NQ/TW (TTHC Lào Cai mới tại khu vực tỉnh Yên Bái cũ; văn bản ngoài kho → `TODO_VERIFY_CLAUSE` đúng). | Đạt, `verified = true` |
| 5 | P-T-A05 | A_direct | Khớp `NQ-202#D1.K5` (Bắc Giang + Bắc Ninh → Bắc Ninh) và NQ 60-NQ/TW (TTHC tại khu vực Bắc Giang cũ). | Đạt, `verified = true` |
| 6 | P-T-A06 | A_direct | Khớp `NQ-202#D1.K6` (Thái Bình + Hưng Yên → Hưng Yên). | Đạt, `verified = true` |
| 7 | P-T-A07 | A_direct | Khớp `NQ-202#D1.K7` (Hải Dương + Hải Phòng → TP Hải Phòng). | Đạt, `verified = true` |
| 8 | P-T-A08 | A_direct | Khớp `NQ-202#D1.K8` (Hà Nam + Nam Định + Ninh Bình → Ninh Bình). | Đạt, `verified = true` |
| 9 | P-T-A09 | A_direct | Khớp `NQ-202#D1.K9` (Quảng Bình + Quảng Trị → Quảng Trị) và NQ 60-NQ/TW (TTHC tại khu vực Quảng Bình cũ). | Đạt, `verified = true` |
| 10 | P-T-A10 | A_direct | Khớp `NQ-202#D1.K12` (Bình Định + Gia Lai → Gia Lai) và NQ 60-NQ/TW (TTHC tại khu vực Bình Định cũ). | Đạt, `verified = true` |
| 11 | P-T-A11 | A_direct | Khớp `NQ-202#D1.K16` (TP.HCM + BR-VT + Bình Dương; 6.772,59 km²; 14.002.598 người ≈ 14 triệu). | Đạt, `verified = true` |
| 12 | P-T-A12 | A_direct | Khớp `NQ-202#D1.K18` (Long An + Tây Ninh → Tây Ninh) và NQ 60-NQ/TW (TTHC tại khu vực Long An cũ). | Đạt, `verified = true` |
| 13 | P-T-A13 | A_direct | Khớp `NQ-202#D1.K23` (Kiên Giang + An Giang → An Giang) và NQ 60-NQ/TW (TTHC tại khu vực Kiên Giang cũ). | Đạt, `verified = true` |
| 14 | P-T-A14 | A_direct | Khớp đủ 11/11 đơn vị không sắp xếp trong `NQ-202#D1.K24`. | Đạt, `verified = true` |
| 15 | P-T-A15 | A_direct | Khớp `NQ-202#D1.K15` (Phú Yên + Đắk Lắk → Đắk Lắk). | Đạt, `verified = true` |
| 16 | P-T-B01 | A_direct | Khớp tổng 3.321 ĐVHC cấp xã (xã, phường, đặc khu) cộng từ 34 NQ cấp xã (`commune_lineage.csv`); `TODO_VERIFY_CLAUSE` đúng. | Đạt, `verified = true` |
| 17 | P-T-B02 | A_direct | Khớp `NQ-1656#D1.K127` (Hà Nội: 126 = 51 phường + 75 xã). | Đạt, `verified = true` |
| 18 | P-T-B03 | A_direct | Xác minh `hanoi.gov.vn` (Thông báo 729/TB-UBND): trụ sở UBND phường Hoàn Kiếm tại 126 Hàng Trống (ngoài kho → `TODO_VERIFY_CLAUSE` đúng). | Đạt, `verified = true` |
| 19 | P-T-B04 | A_direct | Xác minh ranh giới phường Hoàn Kiếm mới: giáp Hồng Hà (Đông), Ba Đình (Bắc/Tây), Cửa Nam (Nam) — đúng. Nên chuyển `gold_clause_ids` sang `TODO_VERIFY_CLAUSE` (mục 3.2). | Đạt nội dung, `verified = true` |
| 20 | P-T-B05 | A_direct | Khớp `NQ-1671#D1.K96–K98` + xác minh `daknong.gov.vn` / `baolamdong.vn`: đủ 11/11 đơn vị cũ của huyện Đắk R'lấp ghép thành 3 xã Kiến Đức, Nhân Cơ, Quảng Tín (tỉnh Lâm Đồng). | Đạt, `verified = true` |
| 21 | P-T-B06 | A_direct | Khớp `NQ-1687#D1.K110` (Phường 1, 3, 9 TP Trà Vinh → phường Trà Vinh, tỉnh Vĩnh Long). | Đạt, `verified = true` |
| 22 | P-T-B07 | A_direct | Khớp `NQ-1663#D1.K77` (xã Bình Ân + xã Tân Điền → xã Tân Điền, tỉnh Đồng Tháp). | Đạt, `verified = true` |
| 23 | P-T-B08 | A_direct | Khớp `NQ-1687#D1.K17` (xã Nhơn Bình, Trà Côn, Tân Mỹ + một phần TT Tam Bình → xã Trà Côn, tỉnh Vĩnh Long). | Đạt, `verified = true` |
| 24 | P-T-C01 | A_direct | Khớp `LUAT-72#D1.K1`, `D2.K1` (2 cấp: cấp tỉnh và cấp xã). | Đạt, `verified = true` |
| 25 | P-T-C02 | A_direct | Khớp `NQ-203#D2.K2`, `LUAT-72#D51.K3` (kết thúc cấp huyện từ 01/7/2025). | Đạt, `verified = true` |
| 26 | P-T-C03 | A_direct | Khớp `LUAT-72#D1.K1` (xã, phường, đặc khu). | Đạt, `verified = true` |
| 27 | P-T-C04 | A_direct | Khớp tổng 13 đặc khu từ 34 NQ cấp xã (`commune_lineage.csv`); `TODO_VERIFY_CLAUSE` đúng. | Đạt, `verified = true` |
| 28 | P-T-C05 | A_direct | Khớp `NQ-1667#D1.K65` (đặc khu Trường Sa thuộc tỉnh Khánh Hòa). | Đạt, `verified = true` |
| 29 | P-T-C06 | A_direct | Khớp `NQ-1654#D1.K95` (đặc khu Phú Quốc thuộc tỉnh An Giang). | Đạt, `verified = true` |
| 30 | P-T-C07 | A_direct | Khớp `NQ-1685#D1.K163` (đặc khu Côn Đảo thuộc TP.HCM). | Đạt, `verified = true` |
| 31 | P-T-C08 | A_direct | Đúng pháp lý: thành phố thuộc tỉnh là cấp huyện đã kết thúc 01/7/2025; TP Phan Thiết cũ nay là 5 phường (Bình Thuận, Mũi Né, Phú Thủy, Phan Thiết, Tiến Thành — `NQ-1671#D1.K109–K113`) thuộc Lâm Đồng. Nên gắn khoản vàng (mục 3.2). | Đạt nội dung, `verified = true` |
| 32 | P-T-D01 | E_procedure | Khớp `NQ-190#D10.K2` (không bắt buộc đổi giấy tờ còn hạn) + chủ trương miễn lệ phí (CV 43-CV/BCĐ). | Đạt, `verified = true` |
| 33 | P-T-D02 | E_procedure | Xác minh Công văn `43-CV/BCĐ` (20/3/2025): không thu phí, lệ phí đổi giấy tờ do sắp xếp ĐVHC (ngoài kho → `TODO_VERIFY_CLAUSE` đúng). | Đạt, `verified = true` |
| 34 | P-T-D03 | E_procedure | Khớp `NQ-190#D10.K1`, `D10.K2` (sổ đỏ còn hiệu lực tiếp tục sử dụng, không bắt buộc cấp đổi). | Đạt, `verified = true` |
| 35 | P-T-D04 | E_procedure | Đúng theo hướng dẫn của Bộ Công an (cập nhật CSDL quốc gia về dân cư & hiển thị trên VNeID; ngoài kho → `TODO_VERIFY_CLAUSE` đúng). | Đạt, `verified = true` |
| 36 | **P-T-D05** | E_procedure | **Sai tên đơn vị chủ quản:** `sapnhap.bando.com.vn` thuộc **Nhà xuất bản Tài nguyên – Môi trường và Bản đồ Việt Nam** (Bộ NN&MT), không phải Cục Đo đạc, Bản đồ và Thông tin địa lý Việt Nam (mục 2). | **Cần sửa nhẹ**, giữ `verified = false` |
| 37 | P-T-D06 | E_procedure | Khớp `LUAT-72#D54.K8` (thủ tục cấp huyện chuyển về cấp xã/tỉnh, nộp qua cấp xã hoặc Cổng DVC). | Đạt, `verified = true` |
| 38 | P-T-E01 | B_obsolete_trap | Khớp `NQ-1656#D1.K1` + `NQ-203#D2.K2` + Thông báo `729/TB-UBND` (126 Hàng Trống). | Đạt, `verified = true` |
| 39 | P-T-E02 | B_obsolete_trap | Đúng pháp lý (huyện Đắk R'lấp không còn, nay là 3 xã thuộc Lâm Đồng). Nên gắn khoản vàng có sẵn trong kho (mục 3.2). | Đạt nội dung, `verified = true` |
| 40 | P-T-E03 | B_obsolete_trap | Khớp `NQ-202#D1.K16` (Bình Dương hợp nhất vào TP.HCM) + `NQ-203#D2.K2` (không còn cấp huyện). | Đạt, `verified = true` |
| 41 | P-T-E04 | B_obsolete_trap | Khớp `NQ-202#D1.K14` + Luật 72 (TP Phan Thiết cấp huyện không còn, thuộc Lâm Đồng). | Đạt, `verified = true` |
| 42 | P-T-E05 | B_obsolete_trap | Khớp `NQ-202#D1.K8` (Hà Nam đã hợp nhất vào Ninh Bình). | Đạt, `verified = true` |
| 43 | P-T-E06 | B_obsolete_trap | Khớp `NQ-202#D1.K10` (Quảng Nam hợp nhất vào TP Đà Nẵng, không còn TP thuộc tỉnh). | Đạt, `verified = true` |
| 44 | P-T-E07 | B_obsolete_trap | Khớp `NQ-1671#D1.K119` + `NQ-202#D1.K14` (đặc khu Phú Quý thuộc Lâm Đồng). | Đạt, `verified = true` |
| 45 | P-T-E08 | B_obsolete_trap | Khớp `NQ-202#D1.K24` (từ 2025 có 34 tỉnh, TP). Nên thêm cụm `"không còn"` vào `gold_answer.text` để `auto_label` chấm đúng (mục 3.1). | Đạt nội dung, `verified = true` |
| 46 | P-T-F01 | F_rumor | Khớp Công văn `10988/BNV-CQĐP` (21/11/2025) bác tin đồn còn 16 tỉnh. Nên đổi `answer_type` → `yes_no` (mục 3.1). | Đạt nội dung, `verified = true` |
| 47 | P-T-F02 | F_rumor | Khớp Công văn `10988/BNV-CQĐP` (không có chủ trương sáp nhập cấp tỉnh lần 2; không bị ảnh hưởng bởi CV 6218 vì câu chỉ hỏi cấp tỉnh). Nên đổi `answer_type` → `yes_no` (mục 3.1). | Đạt nội dung, `verified = true` |
| 48 | P-T-F03 | F_rumor | Khớp `NQ-190#D10.K1–K2`. Nên gắn khoản vàng (mục 3.2) và đổi `answer_type` → `yes_no` (mục 3.1). | Đạt nội dung, `verified = true` |
| 49 | P-T-F04 | F_rumor | Khớp CV `43-CV/BCĐ` (miễn phí/lệ phí) + `NQ-190#D10.K2` + cảnh báo lừa đảo của cơ quan công an. Nên đổi `answer_type` → `yes_no` (mục 3.1). | Đạt nội dung, `verified = true` |
| 50 | P-T-F05 | F_rumor | Khớp `NQ-202#D1.K24` (Quốc hội thông qua ngày 12/6/2025). Nên gắn `NQ-202-2025-QH15#D1.K24` (mục 3.2) và đổi `answer_type` → `yes_no` (mục 3.1). | Đạt nội dung, `verified = true` |
