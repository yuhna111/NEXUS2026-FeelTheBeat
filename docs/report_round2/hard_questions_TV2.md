# Câu hỏi khó phần RAG và giám khảo (TV2 bổ sung cho danh sách của Vinh, 15/12/2026)

> Ý trả lời ngắn để ôn; khi trả lời thật, nói bằng lời của mình. Số lấy từ `main` (đóng băng 11/12) và `results/judge_w5/`.

1. **Recall@5 đã 0,85, sao vẫn còn lỗi thời?**
   Hai phần ba câu lỗi thời ở C4 (45/68) xảy ra khi khoản đúng đã có trong prompt: đó là lỗi sinh, mô hình tin trí nhớ cũ hơn tài liệu. Truy xuất chỉ giải quyết được phần còn lại.

2. **Vì sao truy xuất tốt hơn (C2 → C3) mà lỗi thời không giảm?**
   Theo cả hai giám khảo, C2 → C3 không giảm có ý nghĩa (Haiku: p = 0,58 và 1,0), dù Recall tăng từ 0,70 lên 0,85. Cái làm giảm là prompt thời gian trên cùng đoạn văn (C3 → C4). Đây là kết quả phụ vì C2, C3 không chấm tay. Mẫu 60 câu C3 chấm tay (15/12) cho thấy mức giảm C3 → C4 đúng với Gemini và Llama nhưng không thấy ở Qwen (Bảng B7), nên không nói "giảm ở cả 3 mô hình".

3. **Vì sao chọn chia đoạn theo Điều–Khoản thay vì cắt cố định?**
   Trên 61 câu pilot, chia theo khoản cho Recall@5 cao hơn ở mọi bộ truy xuất (lai + xếp hạng lại: 0,853 so với 0,770), và mã khoản khớp với khoản vàng nên chấm được truy xuất trực tiếp.

4. **Nhóm câu B (bẫy tiền đề cũ) truy xuất chỉ 28/57, có phải bộ truy xuất kém?**
   Khoản vàng của nhóm B là quy định chung "kết thúc hoạt động cấp huyện", ít trùng từ với câu hỏi về một huyện cụ thể. 10/29 câu "trượt" đã lấy được khoản lân cận nói cùng ý (38/57 nếu tính tương đương), nên Recall theo khoản vàng là cận dưới. Hướng sửa: mở rộng truy vấn cho câu hỏi cấp huyện.

5. **Giám khảo Haiku được chọn sau khi đã thấy κ, có thiên lệch không?**
   Có thể, nhóm đã ghi rõ. Prompt giữ nguyên từ tuần 4, chạy cùng một prompt cho cả hai giám khảo; Haiku chỉ dùng cho kết quả phụ C2/C3; số chính C0/C4 vẫn là nhãn người. Nhóm chấm tay thêm một mẫu 60 câu C3 để kiểm tra lại giám khảo (kết quả so sánh ở `results/judge_w5/c3_check_w6.md` nếu kịp).

6. **Dùng Claude làm giám khảo trong khi Claude cũng hỗ trợ viết code, có xung đột không?**
   Claude không thuộc họ mô hình nào được đánh giá (Gemini, Qwen, Llama), nên không chấm bài của chính mình. Nhãn chính do người chấm mù; AI không dùng để gán nhãn chính.

7. **Temperature 0 và chỉ chạy một lần, kết quả có ổn định không?**
   Chạy lặp Qwen ba lần ở temperature 0 thì trùng 74–80/80 câu, nên chạy lặp gần như không đo thêm được phương sai. Nhóm báo khoảng tin cậy bootstrap theo câu hỏi và ghi "một lần chạy" vào phần hạn chế.

8. **Qwen và Llama dùng bản lượng tử hoá 4-bit, có làm sai lệch kết quả không?**
   Có thể làm giảm chất lượng so với bản đầy đủ; nhóm ghi rõ bản AWQ và phiên bản đã dùng. Kết luận chính là so sánh C0 với C4 trên cùng một mô hình, nên ảnh hưởng lượng tử hoá có mặt ở cả hai phía.
