# Câu hỏi khó vòng 2 – trả lời ngắn

Dec 15, 2026 @Quang Vinh (Vinh soạn; Toản, Huy bổ sung)

Mỗi câu gồm một ý chính và vài con số làm bằng chứng, nói trong khoảng 30–45 giây. Số liệu lấy từ báo cáo vòng 2 (§4, §4.5, §5, §6, Phụ lục B), `results/error_analysis_w5/` và `decisions_1012.md` trên main (commit 6ac8fed, ngày 15/12, đã gồm mẫu C3 chấm tay). Slide viết bằng tiếng Anh nên tên độ đo giữ nguyên tiếng Anh. Ngôn ngữ nói chưa chốt, đang chờ BTC trả lời.

## 1. Người chấm cũng là tác giả, κ 5 nhãn chỉ 0,56: vì sao vẫn tin được kết quả?

**Ý chính:** độ đo chính SR⁺ có độ đồng thuận cao (κ = 0,76). Phần lớn bất đồng nằm ở chỗ không làm thay đổi SR⁺.

- Có ba cách giảm thiên lệch. Thứ nhất, người chấm không biết câu trả lời đến từ mô hình và cấu hình nào. Thứ hai, hướng dẫn v0.5 được đóng băng trước khi chấm tuần 5 và không sửa sau khi thấy nhãn. Thứ ba, người chấm không biết câu nào được chấm chồng.
- Có 17 bất đồng trên 62 câu chấm chồng. Trong đó 9 câu không làm đổi SR hay SR⁺, phần lớn là CORRECT\_CURRENT vs. OTHER\_ERROR. Trước khi phân xử, khoảng chênh giữa giá trị thấp nhất và cao nhất của các tỷ lệ báo cáo chỉ tối đa 0,65 điểm %.
- Thừa nhận: mẫu 62 câu còn nhỏ (κ 5 nhãn có CI 0,39–0,72) và người chấm là tác giả. Cả hai điểm đã ghi trong §4.5 và §6.

*Nếu hỏi tiếp "Ai phân xử?":* TV1 phân xử, mỗi câu có ghi lý do, cả đội duyệt lại. TV1 có chấm 12 trong 17 câu bất đồng, nhưng chỉ 3 câu giữ nhãn của TV1.

## 2. Vì sao sửa 3 nhãn Llama sau khi đã có kết quả?

**Ý chính:** đây là sửa cho đúng định nghĩa nhãn, làm trước khi đóng băng, có khai báo và không đổi kết luận.

- Ba câu là câu đối chứng của Llama ở C0, ban đầu gán STALE. Thực ra đây là câu từ chối và không nhắc đơn vị cũ nào, tức đúng định nghĩa ABSTAIN. Người sửa là chính người chấm ban đầu, sửa ngày 10/12, trước khi đóng băng lúc 9:00 ngày 11/12.
- Đã khai báo ở §4.1 và §6, nhãn gốc vẫn lưu trong dữ liệu.
- Nếu dùng nhãn gốc: SR⁺ của Llama ở C0 là 36,7% thay vì 35,7%, McNemar là 110/2 thay vì 107/2. Không kết luận nào thay đổi.
- Từ 11/12 không sửa nhãn nữa. Nếu phát hiện lỗi thì ghi errata.

## 3. SR⁺ của Llama ở C4 thấp vì mô hình từ chối nhiều: có phải RAG thật sự giúp?

**Ý chính:** với Llama, phần lớn mức giảm là do từ chối, và nhóm đã nói rõ điều này. Bằng chứng RAG giúp thật nằm ở Gemini và Qwen.

- Ở C4, Llama từ chối 194/308 câu, chỉ trả lời 37%. Vì vậy nhóm báo cáo tỷ lệ đúng bên cạnh SR⁺: Llama đạt 30,8%, Gemini đạt 63,3%.
- Chỉ tính các câu Llama có trả lời, SR⁺ vẫn giảm từ 39,7% (C0) xuống 4,4% (C4).
- Với Gemini, SR⁺ giảm từ 61,4% xuống 4,9% và tỷ lệ đúng tăng từ 17,5% lên 63,3%. Đây là trường hợp RAG vừa giảm lỗi thời vừa tăng câu đúng.

## 4. Giám khảo Haiku được chọn sau khi đã thấy κ: có thiên lệch không?

**Ý chính:** có, nhóm thừa nhận. Nhưng Haiku không thay đổi con số chính nào.

- Mọi số liệu ở §4 dùng nhãn luật cộng nhãn người. Haiku chỉ dùng cho C2/C3 trong Phụ lục B, ghi rõ là kết quả phụ.
- Haiku dùng nguyên file prompt của giám khảo đầu tiên. Thay đổi duy nhất là tăng giới hạn token đầu ra từ 256 lên 2.048.
- Nhóm đã chấm tay mù mẫu 60 câu C3 (15/12) để kiểm tra lại giám khảo. Trên mẫu này, κ 5 nhãn của Haiku là 0,63 nhưng κ SR⁺ chỉ 0,41.
- Khi hiệu chỉnh SR⁺ C3 bằng nhãn người, mức giảm C3→C4 vẫn đúng với Gemini và Llama nhưng không thấy ở Qwen (Bảng B7). Vì vậy không nói "prompt thời gian giảm lỗi thời ở cả ba mô hình".
- Hạn chế khác: κ của Haiku ở C4 chỉ 0,45, Haiku đếm thiếu SR⁺ ở C4 đến 6,5 điểm, và vì gọi qua gateway nên không ghim được phiên bản mô hình.

## 5. H1 không được ủng hộ: điều này có nghĩa là gì?

**Ý chính:** với cấp xã, mô hình không nhớ sai thông tin cũ mà không biết gì về xã đó. Muốn trả lời lỗi thời thì trước hết mô hình phải từng biết đáp án cũ.

- H1 (đăng ký ở vòng 1): câu hỏi cấp xã lỗi thời nhiều hơn câu hỏi cấp tỉnh.
- Trên câu bẫy ở C0, SR⁺ cấp xã so với cấp tỉnh là: Gemini 62,7% vs. 73,1% (p = 0,25); Qwen 52,0% vs. 80,8% (p = 0,001, ngược chiều giả thuyết); Llama 22,7% vs. 19,2% (p = 0,67).
- Câu cấp xã nhận nhiều OTHER\_ERROR hơn hẳn, ví dụ Qwen có 32/75 câu xã so với 8/52 câu tỉnh.
- Hàm ý: ở cấp xã, vấn đề chính là thiếu kiến thức chứ không phải kiến thức đã cũ. Giả thuyết đã đăng ký trước nên nhóm báo cáo đúng như kết quả thu được.

## 6. Đã đăng ký thử chatbot có tìm kiếm web, sao không chạy?

**Ý chính:** nhóm chưa chạy cấu hình này và đã ghi rõ trong §6 và trên slide. Đây là hướng phát triển ở §7.

- **\[TODO – cả đội chốt lý do thật.\]** Repo chỉ ghi "chưa chạy", không ghi lý do. Chỉ nói những ý dưới đây nếu đúng là lý do của nhóm:
  - Nhóm ưu tiên cấu hình kiểm soát được: cùng kho 39 văn bản, cùng ngữ cảnh cho C3 và C4, temperature 0. Nhờ vậy mới tách được lỗi truy xuất và lỗi bám trí nhớ (PBER).
  - Khi chạy pilot tuần 1 qua giao diện web, nhóm đã thấy không ghim được phiên bản mô hình (research log tuần 1). Kết quả tìm kiếm web cũng thay đổi theo thời gian, nên khó tái lập.
- Nên nói thêm: chatbot tìm kiếm web có thể lấy phải trang web cũ, nên mức lỗi thời ngoài thực tế có thể cao hơn trong thí nghiệm của nhóm (§6).

## 7. Khác gì ViAdminShift?

**Ý chính:** ViAdminShift đo mô hình có biết bản đồ mới hay không. Nhóm đo thêm vì sao RAG vẫn trả lời sai khi đã có đúng văn bản.

- ViAdminShift (Phan and Nguyen, 2026, arXiv:2611.03171) dựa trên cùng đợt cải cách và lớn hơn nhiều: 7.995 câu, 2.281 đoạn truy xuất lấy từ các phiên bản Wikipedia và đoạn sinh theo mẫu từ bảng chính thức. Nhóm không cạnh tranh về quy mô.
- Nhóm bổ sung bốn điểm:
  1. **Nguồn pháp lý gốc ở cấp khoản:** 39 văn bản, 3.888 khoản. Mỗi câu hỏi có khoản vàng nên đo được Recall@5 (0,847).
  2. **Nhãn BLENDED** rộng hơn nhãn "both" của ViAdminShift: bắt cả câu trả lời đúng tỉnh mới nhưng còn giữ cơ quan cấp huyện đã bị bãi bỏ.
  3. **Bẫy tiền đề sai cấp huyện** (nhóm B, 59 câu). ViAdminShift không có bộ câu hỏi tiền đề sai.
  4. **Tách lỗi truy xuất và lỗi bám trí nhớ** (Recall@5 so với PBER 6,2%). Ngoài ra có thêm nhóm thủ tục (E) và nhóm tin đồn đã bác bỏ (F).

## 8. Còn 6% câu lỗi thời dù đã lấy đúng điều khoản: nguyên nhân và hướng xử lý?

**Ý chính:** nguyên nhân là mô hình tin trí nhớ hơn tài liệu, và lỗi này tập trung ở một mô hình (Qwen).

- Con số: ở C4 có 45/729 câu trả lời lỗi thời dù ít nhất một khoản vàng nằm trong top 5, tức PBER = 6,2%. Qwen chiếm 31/45 (PBER 12,8%), Gemini 12, Llama 2.
- Những câu này chiếm 2/3 số câu lỗi thời còn lại ở C4 (45/68). Như vậy cải thiện truy xuất thôi là chưa đủ.
- *Phân tích phụ (tính lại từ `items_C4.csv` đã đóng băng vào tối 15/12, chưa có trong báo cáo; nếu dùng thì nói rõ là phân tích phụ):* 22/45 là BLENDED, tức mô hình lấy đơn vị mới từ tài liệu nhưng giữ chi tiết cũ từ trí nhớ. 12/45 câu mới có một phần khoản vàng trong ngữ cảnh, trong đó 8 câu thuộc nhóm B.
- Hướng xử lý:
  - **Prompt:** prompt có mốc thời gian (C3→C4) giúp Gemini và Llama, nhưng mẫu C3 chấm tay chưa thấy tác dụng với Qwen (Bảng B7). Với mô hình bám trí nhớ mạnh như Qwen, chỉ sửa prompt là chưa đủ.
  - **Nhóm B:** mở rộng truy vấn cho câu hỏi về đơn vị cấp huyện, hoặc luôn đưa khoản bãi bỏ cấp huyện vào ngữ cảnh.
  - **Triển khai:** cần kiểm tra mô hình có làm theo tài liệu hay không, không chỉ thêm tài liệu vào. Kết quả này cũng khớp với hiện tượng prior bias đã được nêu trong ClashEval và Xie et al.

## Câu dự phòng (Toản, Huy bổ sung)

- **308 câu có ít không?** Mỗi câu đều được kiểm chứng tay với khoản luật. Kiểm định McNemar cho p < 10⁻²⁷ với mọi mô hình, đủ cho kết luận chính. Nhóm E và F nhỏ nên chỉ báo cáo dưới dạng khám phá.
- **Recall nhóm B thấp (28/57)?** Khoản vàng là quy định chung về bãi bỏ cấp huyện nên ít trùng từ với câu hỏi về một huyện cụ thể. Có 10 câu bộ truy xuất lấy khoản ngay cạnh, có cùng nội dung. Nếu tính các câu này thì Recall là 38/57, nhưng số chính vẫn giữ 28/57.
- **Năm 2026 có tỉnh thay đổi tiếp?** Ba tỉnh (Đồng Nai, Quảng Ninh, Bắc Ninh) thay đổi trong năm 2026. Với 19 câu bị ảnh hưởng, nhóm chấp nhận cả đáp án theo năm 2025 lẫn đáp án hiện hành.

TV2 đã bổ sung 8 câu về phần RAG và giám khảo trong `docs/report_round2/hard_questions_TV2.md` (temperature 0, lượng tử hóa 4-bit, chia đoạn theo Điều–Khoản, Claude làm giám khảo). Ôn kèm file đó.

## Cần đội chốt trước buổi tập 18/12

- [ ] Câu 6: lý do thật của việc không chạy chatbot có tìm kiếm web.
- [ ] Câu 8: có dùng phân tích phụ (22 BLENDED, 12 câu chỉ có một phần khoản vàng) hay không.
- [ ] Ngôn ngữ trả lời hỏi đáp (chờ BTC).
