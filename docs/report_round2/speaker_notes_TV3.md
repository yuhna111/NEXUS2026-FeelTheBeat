# Lời nói slide 6, 7 và 10 (TV3, nháp 15/12/2026)

> Đây là bản nháp để Vinh đọc to rồi sửa theo giọng của mình. Chữ trên slide là tiếng Anh. BTC cho 5–7 phút cho cả bài, nên mỗi slide trong bản ngắn chỉ nói khoảng 30–35 giây. Bản dài dùng để ôn cho phần hỏi đáp.
> Số liệu lấy từ `main` (đóng băng 11/12) và mẫu C3 chấm tay ngày 15/12: `results/sr_w5/`, `results/judge_w5/c3_check_w6.md`, §4.1, §4.5 và §6 của báo cáo. Câu trả lời cho câu hỏi khó nằm trong `hard_questions_TV3.md`.

## Bản ngắn để thuyết trình (khoảng 30–35 giây mỗi slide)

**Slide 6 (khoảng 35 giây, nhận lời từ Huy sau slide 5).** Để biết một câu trả lời có lỗi thời hay không, nhóm dùng 5 nhãn. Ngoài đúng, lỗi thời, sai kiểu khác và từ chối, nhóm thêm nhãn BLENDED cho câu trả lời trộn cũ với mới, ví dụ nêu đúng tỉnh mới nhưng vẫn giữ trung tâm hành chính cũ. Chỉ số chính là SR⁺, tức tỷ lệ câu trả lời lỗi thời hoặc trộn. Luật tự động chấm các câu rõ ràng. 619 câu khó được chấm tay mù: người chấm không biết câu trả lời đến từ mô hình hay cấu hình nào, và không dùng AI. Trên 62 câu chấm chồng, độ đồng thuận với SR⁺ đạt κ = 0,76.

**Slide 7 (khoảng 35 giây).** Khi không có truy xuất, 36 đến 61% câu trả lời mô tả bản đồ cũ. Ví dụ, hỏi Gemini đặc khu Côn Đảo thuộc tỉnh nào, mô hình vẫn trả lời Bà Rịa – Vũng Tàu, dù chính chữ "đặc khu" trong câu hỏi chỉ có sau cải cách. Với câu hỏi về huyện đã bị bỏ, mô hình hầu như không phản bác mà trả lời như thể huyện vẫn còn. Llama có tỷ lệ thấp nhất nhưng không phải vì hiểu biết hơn, vì chỉ 13% câu trả lời của Llama là đúng. Giả thuyết H1, cấp xã lỗi thời nhiều hơn cấp tỉnh, không được ủng hộ: với cấp xã, mô hình thường không biết xã đó chứ không phải nhớ thông tin cũ. Tiếp theo, bạn Huy sẽ trình bày RAG thay đổi kết quả này thế nào.

**Slide 10 (khoảng 30 giây, sau slide 9 của Huy).** Nhóm xin nói rõ các hạn chế. Nhóm mới thử 3 mô hình và chưa thử chatbot có tìm kiếm web như đã đăng ký ở vòng 1. Mỗi cấu hình chỉ chạy một lần. Người chấm tay cũng là tác giả, và độ đồng thuận trên 5 nhãn ở mức vừa. Recall theo khoản vàng chỉ là cận dưới. Hướng phát triển gồm mở rộng truy vấn cho câu hỏi về cấp huyện, chấm tay mẫu C3 lớn hơn để đo tác dụng của prompt thời gian, và mở rộng bộ dữ liệu sang các thay đổi năm 2026. Bạn Toản sẽ tóm tắt kết luận.

---

## Bản dài (ôn cho hỏi đáp)

## Slide 6. Five temporal labels; 619 hard cases graded blind by hand

- **5 nhãn:** CORRECT_CURRENT (đúng theo bản đồ mới), STALE (nêu tình trạng trước cải cách), BLENDED (trộn cũ và mới), OTHER_ERROR (sai theo kiểu khác), ABSTAIN (từ chối).
- **Vì sao cần BLENDED:** câu trả lời trộn lấy đơn vị mới từ tài liệu nhưng giữ chi tiết cũ từ trí nhớ. Một bộ chấm đúng/sai sẽ tính một phần những câu này là đúng. Ở C4, BLENDED chiếm 7/15 câu lỗi thời của Gemini và 14/51 câu của Qwen, trong khi ở C0 gần như chỉ có STALE (Gemini 178/189, Qwen 164/165).
- **SR⁺ = STALE + BLENDED** là chỉ số chính. Nhóm báo cáo tỷ lệ đúng bên cạnh SR⁺, vì từ chối không bị tính là lỗi thời.
- **Quy trình chấm:** luật tự động gán nhãn cho 1.229/1.848 câu trả lời. 619 câu còn lại (NEEDS_JUDGE) được chia cho ba người chấm. Người chấm không biết mô hình và cấu hình, thứ tự câu được xáo, và không dùng AI để gán nhãn.
- **Đồng thuận:** 62 câu (10%, chọn ngẫu nhiên) được hai người chấm, người chấm không biết câu nào là câu chấm chồng. κ 5 nhãn = 0,56 [0,39–0,72], κ SR⁺ = 0,76.
- **Bất đồng:** có 17 bất đồng, 9 câu trong số đó không làm đổi SR hay SR⁺. TV1 phân xử ngày 08/12, ghi lý do cho từng câu, cả đội duyệt lại. Trước khi phân xử, các tỷ lệ báo cáo chênh nhau tối đa 0,65 điểm %.
- **Hướng dẫn v0.5** được đóng băng trước khi chấm tuần 5 và không chỉnh theo kết quả κ. Vòng tuần 4 (κ 0,46 trên 100 câu) chỉ dùng để sửa hướng dẫn, không dùng cho kết quả.

## Slide 7. Without retrieval, 36–61% of answers describe the old map

- **SR⁺ ở C0:** Gemini 61,4% (đúng 17,5%), Qwen 53,6% (đúng 16,9%), Llama 35,7% (đúng 13,3%).
- **Nhóm B (bẫy tiền đề cũ):** câu trả lời lỗi thời ở 45, 35 và 45 trên 59 câu (Gemini, Qwen, Llama). Mô hình trả lời như thể huyện vẫn còn thay vì chỉ ra rằng cấp huyện đã bị bỏ. Đây là số đếm SR⁺ trên nhóm B, nhóm không dùng nhãn riêng kiểu "chấp nhận tiền đề".
- **Ví dụ P-V-B08:** Gemini ở C0 trả lời Côn Đảo thuộc Bà Rịa – Vũng Tàu, bị gán STALE. Ở C4, Gemini lấy được NQ 1685/NQ-UBTVQH15, Điều 1, khoản 163 làm đoạn đầu tiên và trả lời đúng là đặc khu thuộc TP Hồ Chí Minh.
- **Llama:** SR⁺ thấp vì biết ít, có 126 câu OTHER_ERROR và 31 câu ABSTAIN. Nếu dùng 3 nhãn gốc trước khi sửa ngày 10/12, SR⁺ C0 của Llama là 36,7%, không kết luận nào thay đổi.
- **H1:** trên câu bẫy ở C0, SR⁺ cấp xã so với cấp tỉnh là: Gemini 62,7% vs. 73,1% (p = 0,25); Qwen 52,0% vs. 80,8% (p = 0,001, ngược chiều giả thuyết); Llama 22,7% vs. 19,2% (p = 0,67). Câu cấp xã nhận nhiều OTHER_ERROR hơn, ví dụ Qwen có 32/75 câu xã so với 8/52 câu tỉnh. Mô hình phải từng biết đáp án cũ thì mới trả lời lỗi thời được.
- **Câu đối chứng:** trên 28 câu có đáp án không đổi, Gemini và Qwen trả lời đúng 20 và 23 câu ở C0. Điều này cho thấy mô hình không sai chỉ vì tưởng mọi thứ đều đã đổi.

## Slide 10. Limitations and future work

- **Chatbot có tìm kiếm web:** đã đăng ký ở vòng 1 nhưng chưa chạy, và đã ghi ở §6. Lý do cụ thể nhóm thống nhất xem câu 6 trong `hard_questions_TV3.md`. Ngoài thực tế, chatbot có thể lấy phải trang web cũ, nên mức lỗi thời có thể cao hơn trong thí nghiệm của nhóm.
- **Một lần chạy, temperature 0:** chạy lặp Qwen 3 lần thì trùng 74–80/80 câu. Nhóm báo khoảng tin cậy bootstrap theo câu hỏi.
- **Người chấm là tác giả:** có chấm mù và đóng băng hướng dẫn, nhưng mẫu chấm chồng nhỏ (62 câu) và chỉ có 7 câu của Llama.
- **Recall là cận dưới:** nhóm B đạt 28/57. Có 10 câu lấy được khoản ngay cạnh, có cùng nội dung. Nếu tính các câu này thì Recall nhóm B là 38/57.
- **Mẫu C3 chấm tay (15/12):** 60 câu, κ SR⁺ giữa người và Haiku chỉ 0,41. Ước lượng hiệu chỉnh cho thấy prompt thời gian (C3→C4) giúp Gemini và Llama nhưng chưa thấy tác dụng ở Qwen. Mẫu còn nhỏ nên cần chấm thêm.
- **Hướng phát triển là việc sau vòng 2,** không phải cam kết trước 20/12.

> **Cần sửa trên slide 10 (Google Slides):** dòng *"Hand-grade a sample of C3 to measure the prompt effect with human labels"* đã cũ vì mẫu 60 câu đã chấm xong. Đề xuất thay bằng: *"Grade a larger C3 sample: a first 60-answer sample suggests the date-aware prompt helps Gemini and Llama, not Qwen"*.
