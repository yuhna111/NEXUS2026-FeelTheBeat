# Dàn slide thuyết trình vòng 2 (TV2, nháp 09/12/2026)

> Giả định: **10 phút trình bày**, một người nói (Huy), chưa có mẫu slide. Đổi thời lượng thì xem ghi chú "cắt" ở từng slide.
> Mọi số lấy từ `main` (`results/sr_w5/`, `results/error_analysis_w5/`, `results/judge_w5/`), đóng băng sau họp 11/12.
> Biểu đồ: `figures/sr_plus_c0_vs_rag_vi.png` (tiếng Việt) hoặc `_en.png` (tiếng Anh). Ví dụ: `slide_assets_w5.md`.
> Tiêu đề mỗi slide viết thành **một câu kết luận**, để người nghe chỉ đọc tiêu đề cũng nắm được ý.

| # | Tiêu đề (câu kết luận) | Thời gian |
|---|---|---|
| 1 | Mô hình ngôn ngữ còn "sống" ở bản đồ 63 tỉnh | 0:30 |
| 2 | Cải cách 01/07/2025 thay đổi gần như mọi địa chỉ | 1:00 |
| 3 | Câu hỏi nghiên cứu: lỗi thời bao nhiêu, kiểu gì, RAG cứu được đến đâu | 0:30 |
| 4 | 308 câu hỏi, mỗi câu gắn với một khoản luật | 1:00 |
| 5 | So sánh trả lời từ trí nhớ (C0) với RAG theo điều khoản (C4) | 1:00 |
| 6 | Chấm 5 nhãn, phần khó chấm tay mù | 0:45 |
| 7 | Không có truy xuất: 36–61% câu trả lời lỗi thời | 1:15 |
| 8 | Có RAG: lỗi thời giảm còn 2–17% | 1:15 |
| 9 | Hai phần ba lỗi còn lại xảy ra khi tài liệu đúng đã nằm trong prompt | 1:15 |
| 10 | Hạn chế và việc đến báo cáo cuối | 1:00 |
| 11 | Kết luận | 0:30 |
| | Dự phòng (không trình bày, dùng khi hỏi đáp): B1–B4 | |

---

## Slide 1. Mô hình ngôn ngữ còn "sống" ở bản đồ 63 tỉnh

- Tên đề tài, đội FeelTheBeat, mã NEXUS2026-A012, tên 3 thành viên.
- Một dòng hook: *"Hỏi chatbot: Côn Đảo thuộc tỉnh nào? → Bà Rịa - Vũng Tàu."* (Sai từ 01/07/2025.)

**Lời nói:** "Nếu hôm nay bạn hỏi một chatbot Côn Đảo thuộc tỉnh nào, rất có thể nó trả lời Bà Rịa - Vũng Tàu. Từ 01/07/2025 câu đó đã sai. Đề tài của nhóm đo xem lỗi này phổ biến đến đâu và RAG sửa được bao nhiêu."

## Slide 2. Cải cách 01/07/2025 thay đổi gần như mọi địa chỉ

- 63 → **34** tỉnh, thành phố.
- **Bỏ cấp huyện**: chính quyền địa phương còn 2 cấp.
- 10.559 → **3.321** đơn vị cấp xã.
- Hình gợi ý: hai bản đồ trước/sau, hoặc 3 con số lớn.

**Lời nói:** Một thay đổi lớn, xảy ra một lần, có ngày rõ ràng. Phần lớn mô hình được huấn luyện trước ngày đó, và tiếng Việt lại là ngôn ngữ ít tài nguyên. Người dân hỏi chatbot về địa chỉ, cơ quan, thủ tục, nên trả lời sai có hậu quả thật.

## Slide 3. Câu hỏi nghiên cứu

- **RQ1.** Câu trả lời của LLM lỗi thời đến mức nào?
- **RQ2.** Lỗi kiểu gì? Mô hình có chấp nhận tiền đề cũ (ví dụ "chủ tịch huyện X") không?
- **RQ3.** RAG giảm lỗi thời bao nhiêu, và vì sao vẫn thất bại?

**Cắt nếu thiếu giờ:** gộp vào slide 2.

## Slide 4. 308 câu hỏi, mỗi câu gắn với một khoản luật

- Kho văn bản: **39 văn bản pháp lý**, 3.888 khoản (NQ 202, NQ 203, Luật 72/2025/QH15, 34 nghị quyết cấp xã…).
- Bảng 6 nhóm câu hỏi:

| Nhóm | Mục đích | Số câu |
|---|---|---|
| A | Tra cứu trực tiếp | 152 |
| B | Bẫy tiền đề cũ | 59 |
| C | Đa bước không gian | 33 |
| D | Trước / sau | 29 |
| E | Thủ tục, thẩm quyền | 18 |
| F | Tin đồn đã bác bỏ | 17 |

- Mỗi câu có đáp án đúng, khoản luật làm căn cứ, tên đơn vị cũ; mỗi câu được người không viết câu đó đối chiếu với văn bản gốc (307/308 câu đã xác minh, theo §2.4).

**Lời nói:** Điểm khác của bộ dữ liệu là mỗi câu đều truy về được một khoản cụ thể, nên vừa chấm được câu trả lời, vừa chấm được truy xuất.

## Slide 5. So sánh trả lời từ trí nhớ (C0) với RAG theo điều khoản (C4)

- Sơ đồ ngang: Câu hỏi → [BM25 + BGE-M3 → RRF → bge-reranker] → top-5 khoản → LLM + prompt thời gian → câu trả lời.
- **C0:** không truy xuất. **C4:** RAG lai + prompt nêu mốc 01/07/2025, ưu tiên tài liệu, cho phép trả lời "Không đủ thông tin".
- 3 mô hình: **Gemini 3.5 Flash-Lite** (API), **Qwen2.5-7B** và **Llama-3.1-8B** (mã nguồn mở, vLLM trên GPU T4). Temperature 0.
- Chia đoạn theo Điều–Khoản: Recall@5 = **0,847** trên 287 câu có khoản vàng.

**Lời nói:** Nhóm cũng chạy C2 (chỉ dense) và C3 (lai, prompt thường), nhưng kết quả chính là C0 so với C4 vì hai cấu hình này được chấm tay đầy đủ.

## Slide 6. Chấm 5 nhãn, phần khó chấm tay mù

- 5 nhãn: **CORRECT_CURRENT**, **STALE**, **BLENDED** (trộn cũ và mới), OTHER_ERROR, ABSTAIN.
- Chỉ số chính **SR⁺ = STALE + BLENDED**.
- Luật tự động chấm phần rõ ràng; **619 câu khó chấm tay mù** (ẩn mô hình và cấu hình, xáo thứ tự).
- 62 câu chấm chồng: κ = 0,56 (5 nhãn), **0,76** cho SR⁺; 17 câu bất đồng được phân xử có ghi lý do.

**Lời nói:** BLENDED là đóng góp riêng: mô hình biết có sáp nhập nhưng vẫn ghép với thông tin cũ, ví dụ tỉnh mới nhưng trung tâm hành chính cũ.

## Slide 7. Không có truy xuất: 36–61% câu trả lời lỗi thời

- Cột C0 của biểu đồ (hoặc bảng): Gemini **61,4%**, Qwen **53,6%**, Llama **35,7%**.
- **Bẫy tiền đề cũ (nhóm B):** lỗi thời ở 45/59 (Gemini), 35/59 (Qwen), 45/59 (Llama) câu: mô hình trả lời như thể huyện vẫn còn, không chỉ ra cấp huyện đã bị bỏ.
- Ví dụ thật: Gemini, câu P-V-B08. *"Côn Đảo hiện thuộc tỉnh Bà Rịa - Vũng Tàu."* → STALE, dù chính câu hỏi đã dùng chữ "đặc khu".
- Lưu ý: Llama thấp nhất **không** có nghĩa là hiểu biết tốt hơn. Chỉ 13% câu C0 của Llama đúng, phần còn lại sai kiểu khác hoặc từ chối.

**Lời nói:** Trả lời RQ1 và RQ2. Lỗi thời là lỗi phổ biến nhất ở cả 3 mô hình, và mô hình gần như không phản bác tiền đề sai.

## Slide 8. Có RAG: lỗi thời giảm còn 2–17%

- **Biểu đồ chính:** `figures/sr_plus_c0_vs_rag_vi.png`.
- C4: Gemini **4,9%**, Qwen **16,6%**, Llama **1,6%**. McNemar p < 10⁻²⁷ ở cả 3 mô hình.
- Ví dụ Côn Đảo sau RAG: *"…đặc khu Côn Đảo thuộc Thành phố Hồ Chí Minh."* (dẫn NQ 1685) → CORRECT.
- Ghi chú nhỏ: Llama ở C4 từ chối 194/308 câu, nên SR⁺ thấp phần lớn nhờ từ chối.

**Lời nói:** RAG giảm lỗi thời rất mạnh và có ý nghĩa thống kê ở cả 3 mô hình. Nhưng Qwen vẫn còn 1/6 câu lỗi thời, và slide sau giải thích vì sao.

## Slide 9. Hai phần ba lỗi còn lại xảy ra khi tài liệu đúng đã nằm trong prompt

- Bảng 2 rút gọn: khi khoản vàng nằm trong top-5, vẫn lỗi thời **45/729 (PBER 6,2%)**; khi truy xuất trượt, lỗi thời 23/132 (17,4%).
- Trong 68 câu lỗi thời ở C4 có khoản vàng, **45 câu xảy ra khi khoản đúng đã nằm trong top-5**, tức mô hình bám trí nhớ cũ. (C4 có tổng 71 câu lỗi thời; 3 câu không có khoản vàng.)
- Qwen rõ nhất: PBER **12,8%**; ở nhóm B, Qwen vẫn lỗi thời 27/59 câu dù có RAG.
- Điểm yếu truy xuất: nhóm B chỉ 28/57. Khoản vàng là quy định chung "kết thúc cấp huyện", ít trùng từ với câu hỏi về một huyện cụ thể.

**Lời nói:** Trả lời RQ3. Truy xuất tốt chưa đủ. Phần lớn lỗi còn lại là lỗi sinh: mô hình đọc tài liệu đúng nhưng vẫn tin trí nhớ cũ.

## Slide 10. Hạn chế và việc đến báo cáo cuối

- Hạn chế:
  - Chỉ 3 mô hình, chưa thử chatbot có tìm kiếm web.
  - Mỗi cấu hình chạy một lần.
  - Chấm tay do chính nhóm làm, κ 5 nhãn ở mức vừa.
  - Recall theo khoản vàng là cận dưới.
- Việc đến báo cáo cuối: [TV1 điền theo §7 của báo cáo; ví dụ chấm tay mẫu C3, mở rộng truy vấn cho câu hỏi cấp huyện].

**Cắt nếu thiếu giờ:** chỉ đọc 2 hạn chế đầu.

## Slide 11. Kết luận

1. Không có truy xuất, **36–61%** câu trả lời của LLM về địa giới hành chính mới là lỗi thời.
2. RAG theo điều khoản kèm prompt thời gian giảm lỗi thời xuống **2–17%**.
3. Lỗi còn lại chủ yếu do mô hình **bám trí nhớ cũ dù đã có tài liệu đúng**, chứ không phải do truy xuất.

Kèm link repo và lời cảm ơn.

---

## Slide dự phòng (dùng khi hỏi đáp)

- **B1. Kết quả phụ C0 → C2 → C3 → C4** (giám khảo LLM, Phụ lục B): truy xuất tốt hơn (C2→C3) không giảm lỗi thời có ý nghĩa; prompt thời gian (C3→C4) thì có. Phải nói rõ: κ giám khảo dưới 0,6, chỉ là xu hướng.
- **B2. SR⁺ theo nhóm câu hỏi** (C0 → C4, từ `results/sr_w5/items.csv`): nhóm B của Qwen 35/59 → 27/59, giảm ít nhất.
- **B3. Phân bố 5 nhãn** theo mô hình × cấu hình: ở C4, Llama có ABSTAIN 194/308.
- **B4. Độ đồng thuận**: κ theo từng cặp người chấm, các kiểu bất đồng chính (CORRECT/OTHER_ERROR, không ảnh hưởng SR⁺).

## Câu hỏi dễ gặp (Huy tự chuẩn bị câu trả lời bằng lời của mình)

1. Sao không dùng LLM chấm toàn bộ cho nhanh?
2. Llama có SR⁺ thấp nhất, vậy Llama tốt nhất à?
3. Recall 0,85 rồi, sao vẫn còn lỗi thời?
4. Bộ 308 câu có đủ lớn không? Nhóm E, F chỉ 17–18 câu.
5. Người chấm biết mô hình nào không? Có thiên vị không?
6. Năm 2026 lại có thay đổi (Đồng Nai, Quảng Ninh, Bắc Ninh), xử lý thế nào?
7. Khác gì ViAdminShift?
