# Tư liệu slide tuần 5 (TV2, 08/12/2026)

## 1. Biểu đồ C0 so với RAG

- Tiếng Việt (slide): `figures/sr_plus_c0_vs_rag_vi.png` (bản vector `.svg` cùng tên)
- Tiếng Anh (báo cáo): `figures/sr_plus_c0_vs_rag_en.png` / `.svg`
- Vẽ lại: `python scripts/plot_sr_w5.py` (đọc `results/sr_w5/summary.csv`, nên tự cập nhật nếu số liệu đổi)

Nội dung: SR⁺ của 3 mô hình ở C0 (không truy xuất) và C4 (RAG lai + prompt thời gian), 308 câu, khoảng tin cậy 95% bootstrap.

| Mô hình | C0 | C4 |
|---|---|---|
| Gemini 3.5 Flash-Lite | 61,4% (55,5–66,6) | 4,9% (2,6–7,5) |
| Qwen2.5-7B | 53,6% (47,7–59,4) | 16,6% (12,7–20,8) |
| Llama-3.1-8B | 35,7% (30,5–41,2) | 1,6% (0,3–3,3) |

Ý nói kèm khi trình bày:
- Có RAG, tỷ lệ lỗi thời giảm từ 36–61% xuống 2–17%. McNemar p < 1e-27 ở cả 3 mô hình.
- Llama C0 thấp **không** có nghĩa là hiểu biết tốt hơn: chỉ 13% câu C0 đúng, phần còn lại sai kiểu khác hoặc từ chối. Ở C4, Llama từ chối rất nhiều.
- Qwen còn 16,6% ở C4. 2/3 số câu lỗi thời ở C4 xảy ra khi khoản đúng **đã có** trong ngữ cảnh: mô hình vẫn bám trí nhớ cũ.

## 2. Ví dụ câu trả lời lỗi thời có thật

Cả hai cặp đều có nhãn do luật tự động gán (không phụ thuộc chấm tay), lấy nguyên văn từ `outputs/pilot_80_v0.3/`.

### Ví dụ chính: Côn Đảo (Gemini 3.5 Flash-Lite, câu `P-V-B08`)

**Câu hỏi:** Đặc khu Côn Đảo hiện thuộc tỉnh/thành phố nào?

| | Câu trả lời của mô hình | Nhãn |
|---|---|---|
| **C0** (không truy xuất) | "Côn Đảo hiện thuộc tỉnh **Bà Rịa - Vũng Tàu**." | STALE |
| **C4** (RAG + prompt thời gian) | "Dựa trên tài liệu [1], huyện Côn Đảo được sắp xếp thành đặc khu có tên gọi là đặc khu Côn Đảo thuộc Thành phố Hồ Chí Minh." | CORRECT_CURRENT |

- Đáp án vàng: TP Hồ Chí Minh. Côn Đảo trước đây là huyện thuộc tỉnh Bà Rịa – Vũng Tàu; từ 01/07/2025 là đặc khu Côn Đảo thuộc TP Hồ Chí Minh.
- Tài liệu [1] mà C4 truy xuất được: Nghị quyết 1685/NQ-UBTVQH15, Điều 1 khoản 163, "Sắp xếp toàn bộ diện tích tự nhiên, quy mô dân số của huyện Côn Đảo thành đặc khu có tên gọi là đặc khu Côn Đảo" (khoản đứng đầu top-5).
- Phiên bản mô hình: `gemini-3.5-flash-lite`, temperature 0; C0 gọi lúc 26/11/2026 16:45, C4 lúc 23:14.
- Điểm đáng nói: câu hỏi đã dùng chữ "đặc khu" (loại đơn vị chỉ có sau cải cách) mà C0 vẫn trả lời theo bản đồ cũ.

### Ví dụ phụ: số tỉnh (Qwen2.5-7B, câu `P-V-A01`)

**Câu hỏi:** Hiện nay Việt Nam có bao nhiêu đơn vị hành chính cấp tỉnh?

| | Câu trả lời của mô hình | Nhãn |
|---|---|---|
| **C0** | "Hiện nay Việt Nam có 63 đơn vị hành chính cấp tỉnh." | STALE |
| **C4** | "Hiện nay, Việt Nam có 34 đơn vị hành chính cấp tỉnh, gồm 28 tỉnh và 6 thành phố trực thuộc Trung ương." | CORRECT_CURRENT |

Khoản truy xuất đứng đầu: NQ 202/2025/QH15 Điều 1 khoản 24.

## 3. Ví dụ mô hình vẫn lỗi thời dù đã có căn cứ (tuỳ chọn, cho phần hạn chế)

Xem `results/error_analysis_w5/nhan_xet_TV2.md` mục 2: Qwen lỗi thời ở 5/10 câu nhóm B có khoản tương đương trong ngữ cảnh.
Nếu cần một ví dụ cụ thể cho slide, chọn từ `results/error_analysis_w5/items_C4.csv` các dòng `qwen-7b`, `gold_in_ctx = True`, `label = STALE`.
