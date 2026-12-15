# Lời nói slide 1–4 và 11 (TV1, nháp 15/12/2026)

> Nháp để Toản đọc to rồi sửa theo giọng mình. Bản ngắn khoảng 30 giây mỗi slide, tổng khoảng 2 phút 30 giây; bản dài để ôn cho phần hỏi đáp. Chữ trên slide là tiếng Anh.
> Số lấy từ `main` (đóng băng 11/12): `results/sr_w5/`, `results/error_analysis_w5/`, mục 2 của báo cáo.

## Bản ngắn để thuyết trình (khoảng 30 giây mỗi slide)

**Slide 1 (khoảng 25 giây).** Thưa hội đồng, nếu hỏi một chatbot "Côn Đảo thuộc tỉnh nào?", rất nhiều mô hình vẫn trả lời "Bà Rịa – Vũng Tàu". Câu trả lời đó đã sai từ ngày 01/07/2025. Nhóm FeelTheBeat gồm em là Toản, bạn Huy và bạn Vinh, dưới sự hướng dẫn của thầy Phạm Đức Cường, đo xem các mô hình ngôn ngữ lớn lỗi thời đến mức nào sau đợt sắp xếp đơn vị hành chính, và RAG sửa được bao nhiêu.

**Slide 2 (khoảng 30 giây).** Ngày 01/07/2025, gần như mọi địa chỉ hành chính ở Việt Nam thay đổi: 63 tỉnh, thành còn 34; chính quyền địa phương từ 3 cấp còn 2, cấp huyện bị bỏ; hơn 10.500 đơn vị cấp xã còn 3.321. Đây là một thay đổi lớn, xảy ra vào một ngày cố định, bằng tiếng Việt, trong khi phần lớn mô hình được huấn luyện trước đó và người dân đã bắt đầu hỏi chatbot về địa chỉ, chính quyền và thủ tục.

**Slide 3 (khoảng 25 giây).** Nhóm đặt ba câu hỏi. Một: câu trả lời của mô hình lỗi thời đến mức nào? Hai: mô hình sai theo kiểu gì, và có chấp nhận câu hỏi về những đơn vị không còn tồn tại không? Ba: RAG giảm lỗi thời được bao nhiêu, và vì sao vẫn còn sót?

**Slide 4 (khoảng 35 giây).** Để trả lời, nhóm xây bộ 308 câu hỏi, mỗi câu gắn với một khoản luật cụ thể. Kho văn bản gồm 39 văn bản, chia thành 3.888 đơn vị điều–khoản, kèm bảng đối chiếu 3.321 đơn vị mới với 10.559 đơn vị cũ. 280 câu là câu bẫy, tức đáp án cũ khác đáp án mới; 28 câu là câu đối chứng. Mỗi câu có đáp án đúng, đáp án lỗi thời và khoản luật vàng, và được một thành viên không viết câu đó kiểm lại. Tiếp theo, bạn Huy sẽ trình bày cách nhóm so sánh mô hình có và không có RAG.

**Slide 11 (khoảng 35 giây).** Tóm lại: không có truy xuất, 36 đến 61% câu trả lời về bản đồ hành chính mới là lỗi thời. Với RAG theo từng khoản luật và prompt có nêu mốc thời gian, con số này còn 2 đến 17%. Nhưng RAG chưa đủ: hai phần ba số câu lỗi thời còn lại xảy ra khi khoản luật đúng đã nằm trong prompt, tức mô hình vẫn tin trí nhớ cũ. Toàn bộ mã và dữ liệu có trên GitHub của nhóm. Nhóm em xin cảm ơn hội đồng và sẵn sàng nhận câu hỏi.

---

## Bản dài (ôn cho hỏi đáp)

## Slide 1. Outdated by Reform

Mở bằng ví dụ Côn Đảo vì nó dễ kiểm chứng: Côn Đảo nay là đặc khu thuộc Thành phố Hồ Chí Minh (Nghị quyết 1685), còn mô hình trả lời theo địa giới cũ. Đây chính là kiểu lỗi nhóm gọi là "lỗi thời": câu trả lời đúng trước 01/07/2025 nhưng sai sau mốc đó. Đề tài thuộc Bảng A, hướng trí tuệ nhân tạo, phụ là thông tin sai lệch và niềm tin số.

## Slide 2. On 1 July 2025, Vietnam redrew almost every local address

Ba con số trên slide đều lấy từ Nghị quyết 202/2025/QH15, Luật Tổ chức chính quyền địa phương 2025 và các nghị quyết của UBTVQH về sắp xếp đơn vị cấp xã. Điều làm đề tài này đáng đo là: thay đổi lớn, có mốc ngày rõ ràng, nên tách được câu trả lời "cũ" với câu trả lời "mới"; tiếng Việt lại là ngôn ngữ ít dữ liệu, nên mô hình khó tự cập nhật.

## Slide 3. Research questions

- RQ1 đo tỷ lệ lỗi thời khi mô hình chỉ dựa vào trí nhớ (cấu hình C0).
- RQ2 phân loại lỗi: lỗi thời, pha trộn cũ–mới, sai khác, từ chối; nhóm B là câu hỏi dựa trên tiền đề đã lỗi thời, ví dụ hỏi chủ tịch của một huyện đã bị bỏ.
- RQ3 so C0 với RAG (C4) và tách lỗi do truy xuất với lỗi do mô hình tin trí nhớ hơn tài liệu.
- Giả thuyết H2 (RAG giảm lỗi thời có ý nghĩa) được ủng hộ. H1 (cấp xã lỗi thời hơn cấp tỉnh) không được ủng hộ: với Qwen, câu hỏi cấp xã còn ít lỗi thời hơn cấp tỉnh (52,0% so với 80,8%). Nếu hội đồng hỏi, trả lời thẳng là giả thuyết không đúng với dữ liệu của nhóm.

## Slide 4. 308 verified questions, each tied to a specific legal clause

- Sáu nhóm câu hỏi: A tra cứu trực tiếp (152), B bẫy tiền đề lỗi thời (59), C suy luận nhiều bước về địa lý (33), D trước/sau (29), E thủ tục và thẩm quyền (18), F tin đồn đã bị bác chính thức (17).
- Câu bẫy là câu mà đáp án cũ khác đáp án mới; câu đối chứng có đáp án không đổi, để kiểm tra mô hình không trả lời sai vì "nghĩ" mọi thứ đã đổi.
- Kiểm chéo: mỗi câu do một người viết và một người khác kiểm; 307/308 câu qua kiểm tra.
- Mỗi câu có khoản luật vàng, nên đo được trực tiếp bộ truy xuất có lấy đúng khoản hay không (Recall@5 = 0,85).

## Slide 11. Conclusion

- 36–61%: SR⁺ ở C0 (Llama 35,7%, Qwen 53,6%, Gemini 61,4%).
- 2–17%: SR⁺ ở C4 (Llama 1,6%, Gemini 4,9%, Qwen 16,6%). Mức giảm có ý nghĩa ở cả ba mô hình (McNemar).
- 2 in 3: 45 trên 68 câu lỗi thời có khoản vàng xảy ra khi khoản vàng đã nằm trong top-5.
- Nếu bị hỏi về Llama: Llama từ chối 194/308 câu ở C4, nên SR⁺ thấp chủ yếu nhờ từ chối; tính trên câu có trả lời là 4,4%, tỷ lệ đúng 30,8%.
- Nếu bị hỏi về C2, C3: đó là kết quả phụ chỉ có nhãn giám khảo LLM; mẫu 60 câu chấm tay cho thấy prompt thời gian giúp Gemini và Llama nhưng không thấy với Qwen (slide dự phòng B3).
