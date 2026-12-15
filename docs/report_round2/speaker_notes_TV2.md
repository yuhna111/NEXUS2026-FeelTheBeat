# Lời nói slide 5, 8, 9 và slide dự phòng B3 (TV2, nháp 15/12/2026)

> Nháp để Huy đọc to, sửa theo giọng mình. Bản ngắn khoảng 35 giây mỗi slide; bản dài khoảng 1 phút. Từ in nghiêng là chữ trên slide (tiếng Anh).
> Số lấy từ `main` (đóng băng 11/12); kết quả Haiku là kết quả phụ (`results/judge_w5/claude-haiku-5-5/README.md`).

## Bản ngắn để thuyết trình (5–7 phút, khoảng 35 giây mỗi slide)

> BTC cho 5–7 phút cho cả bài. Dùng bản này khi thuyết trình; bản dài bên dưới để ôn cho phần hỏi đáp.

**Slide 5 (khoảng 35 giây).** Nhóm so sánh hai cách trả lời trên cùng 308 câu. C0: mô hình chỉ dựa vào trí nhớ. C4: câu hỏi đi qua bộ truy xuất lai, BM25 kết hợp BGE-M3, xếp hạng lại, lấy 5 khoản luật liên quan nhất, rồi đưa vào prompt có nêu mốc 01/07/2025. Ba mô hình: Gemini, Qwen và Llama. Bộ truy xuất lấy được khoản vàng ở 85% số câu.

**Slide 8 (khoảng 35 giây).** Có RAG, lỗi thời giảm mạnh: Gemini từ 61% xuống 5%, Qwen từ 54% xuống 17%, Llama từ 36% xuống 2%, có ý nghĩa thống kê ở cả ba mô hình. Câu Côn Đảo giờ trả lời đúng là Thành phố Hồ Chí Minh, có dẫn nghị quyết. Lưu ý: Llama từ chối gần hai phần ba số câu, nên con số thấp của Llama chủ yếu là nhờ từ chối.

**Slide 9 (khoảng 40 giây).** Vậy vì sao vẫn còn lỗi? Trong 68 câu lỗi thời, 45 câu xảy ra khi khoản luật đúng đã nằm ngay trong prompt. Mô hình đọc tài liệu nhưng vẫn tin trí nhớ cũ, rõ nhất là Qwen. Phía truy xuất yếu nhất ở câu bẫy về huyện cũ, vì khoản luật chung ít trùng từ với câu hỏi. Kết luận: truy xuất tốt là cần, nhưng chưa đủ.

---

## Bản dài (ôn cho hỏi đáp)

## Slide 5. We compare answers from memory (C0) with clause-level RAG (C4)

Để trả lời câu hỏi RAG giúp được đến đâu, nhóm so sánh hai cách trả lời trên cùng 308 câu hỏi.

Ở **C0**, mô hình chỉ dựa vào trí nhớ, không có tài liệu nào. Ở **C4**, câu hỏi đi qua bộ truy xuất lai: BM25 tìm theo từ khoá, BGE-M3 tìm theo ngữ nghĩa, ghép bằng RRF rồi xếp hạng lại, lấy 5 khoản luật liên quan nhất. Năm khoản này được đưa vào một prompt có nêu rõ mốc 01/07/2025, yêu cầu ưu tiên tài liệu, và cho phép trả lời "không đủ thông tin".

Nhóm thử trên 3 mô hình: Gemini qua API, Qwen và Llama là mô hình mở chạy trên GPU T4, đều ở temperature 0.

Vì kho văn bản được chia theo từng khoản luật, trong 5 khoản lấy về có ít nhất một khoản vàng ở 85% số câu có khoản vàng.

Nhóm cũng chạy hai cấu hình trung gian, C2 và C3; phần đó em sẽ nói ở cuối nếu có câu hỏi.

## Slide 8. With clause-level RAG, stale answers fall to 2–17%

Đây là kết quả chính. Khi có RAG, tỷ lệ trả lời lỗi thời giảm rất mạnh: Gemini từ 61% xuống 5%, Qwen từ 54% xuống 17%, Llama từ 36% xuống 2%. Kiểm định McNemar cho thấy mức giảm có ý nghĩa ở cả ba mô hình.

Không chỉ bớt sai, số câu trả lời đúng cũng tăng: từ khoảng 13–18% lên 31–63%.

Quay lại ví dụ Côn Đảo: không có RAG, Gemini trả lời Bà Rịa - Vũng Tàu; có RAG, nó trả lời đúng là đặc khu Côn Đảo thuộc Thành phố Hồ Chí Minh, và dẫn Nghị quyết 1685.

Có một điểm cần thận trọng: Llama từ chối 194 trên 308 câu ở C4. Tỷ lệ lỗi thời thấp của Llama phần lớn là nhờ từ chối, không phải nhờ trả lời đúng.

Còn Qwen vẫn sai khoảng 1 trên 6 câu. Slide tiếp theo giải thích vì sao.

## Slide 9. Two thirds of the remaining stale answers had the correct clause in the prompt

Vì C3 và C4 dùng chung đoạn văn truy xuất, nhóm tách được lỗi do truy xuất và lỗi do mô hình.

Cột bên trái là những câu bộ truy xuất đã lấy đúng khoản luật. Dù vậy, vẫn có 45 trên 729 câu trả lời lỗi thời, tức 6,2%. Cột bên phải là khi truy xuất trượt: 23 trên 132 câu lỗi thời.

Như vậy, trong 68 câu lỗi thời, có 45 câu, tức hai phần ba, xảy ra khi tài liệu đúng đã nằm ngay trong prompt. Mô hình đọc tài liệu nhưng vẫn tin vào trí nhớ cũ.

Qwen là trường hợp rõ nhất: tỷ lệ này là 12,8%, và ở nhóm câu bẫy tiền đề cũ, Qwen vẫn sai 27 trên 59 câu dù có RAG.

Phía truy xuất cũng có điểm yếu: nhóm câu bẫy chỉ lấy được khoản vàng ở 28 trên 57 câu, vì khoản vàng là quy định chung "kết thúc cấp huyện", ít trùng từ với câu hỏi về một huyện cụ thể.

Kết luận: truy xuất tốt là cần, nhưng chưa đủ.

---

## Slide dự phòng B3 (mới, thêm vào sau B2)

**Tiêu đề:** Backup: a second LLM judge confirms the C2/C3 trend (secondary result)

**Bảng 1.** Agreement with human labels (619 answers, C0 and C4)

| Judge | κ, five labels | κ, SR⁺ |
|---|---|---|
| Mistral-Nemo-12B | 0.49 | 0.46 |
| Claude Haiku 5.5 | **0.64** | **0.70** |

**Bảng 2.** SR⁺ under the Haiku judge (308 questions each)

| Model | C2 dense | C3 hybrid | C4 hybrid + date prompt |
|---|---|---|---|
| Gemini | 12.3% | 11.4% | 0.6% |
| Qwen | 18.2% | 17.9% | 10.1% |
| Llama | — | 17.9% | 1.6% |

**Gạch đầu dòng:**
- Better retrieval (C2 → C3): no significant change (McNemar p = 0.58, 1.0)
- Date-aware prompt on the same passages (C3 → C4): significant drop for all three models under the judge (p ≤ 0.0002); a 60-answer human check on C3 confirms it for Gemini and Llama, not for Qwen
- Secondary result: same prompt as Mistral-Nemo; judge chosen after seeing κ; underestimates SR⁺ on C4

**Ghi chú người nói:** Dùng khi được hỏi về C2, C3, hoặc vì sao truy xuất tốt hơn mà lỗi thời không giảm. Nhóm dùng thêm Claude Haiku 5.5 làm giám khảo thứ hai, giữ nguyên prompt chấm. Haiku vượt ngưỡng κ 0,6, còn Mistral-Nemo thì không. Cả hai giám khảo cho cùng kết luận: tăng chất lượng truy xuất từ C2 lên C3 gần như không đổi tỷ lệ lỗi thời, còn thêm prompt thời gian trên cùng đoạn văn thì giảm rõ. Đây là kết quả phụ: giám khảo được chọn sau khi đã thấy κ, và Haiku hơi đánh giá thấp lỗi thời ở C4.
