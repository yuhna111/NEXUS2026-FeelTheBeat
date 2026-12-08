# Nhận xét phân tích lỗi C4 phía truy xuất (TV2, 08/12/2026)

Bổ sung cho `README.md` của TV1 (cùng thư mục). Số liệu lấy từ `items_C4.csv` (nhãn luật + nhãn người đã phân xử)
và ngữ cảnh C3 đã lưu (`outputs/contexts/<bộ>/C3.jsonl`, C4 dùng lại ngữ cảnh này). Không gán thêm nhãn nào.

## 1. Recall nhóm B là cận dưới, thực tế cao hơn 28/57

29 câu B có khoản vàng mà truy xuất trượt (không tính 2 câu `TODO_VERIFY_CLAUSE`). Khoản vàng của hầu hết các câu này là
Luật 72/2025/QH15 Điều 51 khoản 3 (27 câu) và/hoặc NQ 203/2025/QH15 Điều 2 khoản 2 (25 câu): hai khoản cùng nói
"kết thúc hoạt động của đơn vị hành chính cấp huyện từ 01/07/2025".

**10/29 câu "trượt" thực ra đã lấy được NQ 203/2025/QH15 Điều 2 khoản 3**, ngay cạnh khoản vàng. Khoản này cũng nêu
"kết thúc hoạt động của đơn vị hành chính cấp huyện trong năm 2025" và việc không bầu các chức danh cấp huyện, tức đủ căn cứ
để bác tiền đề "huyện X". Nếu coi ba khoản này là tương đương thì Recall@5 nhóm B là **38/57 thay vì 28/57**.

Đề xuất cho báo cáo: giữ Recall theo khoản vàng làm số chính (đã chốt), ghi chú thêm con số theo "khoản tương đương".
Cách làm lâu dài là thêm trường `equivalent_clause_ids` cho các câu B ở bộ v1.1.

## 2. Khi có căn cứ, mỗi mô hình phản ứng khác nhau

Phân bố nhãn C4 trên 29 câu B bị trượt, tách theo việc ngữ cảnh có khoản tương đương hay không:

| Mô hình | Có khoản tương đương (10 câu) | Không có (19 câu) |
|---|---|---|
| Gemini | 7 đúng, 3 từ chối | 5 đúng, 13 từ chối, 1 lỗi thời |
| Qwen | 2 đúng, 3 từ chối, **5 lỗi thời** | 1 đúng, 4 từ chối, 1 sai khác, **13 lỗi thời** |
| Llama | **10 từ chối** | 16 từ chối, 1 sai khác, 2 lỗi thời |

- **Qwen bám trí nhớ cũ ngay cả khi ngữ cảnh đã đủ:** 5/10 câu có khoản tương đương vẫn lỗi thời. Điều này khớp với PBER cao nhất
  của Qwen (12,8%) trong README: lỗi của Qwen chủ yếu là lỗi sinh, không phải lỗi truy xuất.
- **Gemini dùng được khoản tương đương:** 7/10 đúng. Khi không có căn cứ thì Gemini chủ yếu từ chối (13/19), đúng như prompt C4 yêu cầu.
- **Llama từ chối gần như mọi lúc:** 26/29 câu. SR⁺ C4 của Llama thấp (1,6%) phần lớn vì từ chối, không phải vì trả lời đúng. Cần nói rõ điều này
  khi so 3 mô hình, giống lưu ý về C0 trong `results/sr_w5/README.md`.

## 3. Hướng cải thiện truy xuất (cho phần hướng phát triển)

1. **Mở rộng truy vấn cho câu nhắc đơn vị cấp huyện:** khi câu hỏi có "huyện/quận/thị xã/thành phố thuộc tỉnh", thêm cụm
   "kết thúc hoạt động đơn vị hành chính cấp huyện" vào truy vấn, hoặc luôn đưa Luật 72 Điều 51 khoản 3 vào ngữ cảnh.
   Hai cách này nhắm đúng điểm yếu của nhóm B mà không ảnh hưởng nhóm A (143/146).
2. **Sửa tiêu đề đoạn của điều không có tên:** NQ 203 Điều 2 không có tên điều, nên bộ chia đoạn ghép nguyên khoản 1 ("Nghị quyết này có
   hiệu lực…") vào tiêu đề của mọi khoản trong điều. Mỗi đoạn vì thế mang thêm một câu không liên quan, làm loãng ngữ nghĩa khi nhúng.
   Ảnh hưởng nhỏ, nhưng nên sửa trong `rag/chunkers.py` trước khi chạy bộ v1.1.
3. **Không cần đổi bộ xếp hạng lại:** RRF + bge-reranker-v2-m3 đã đạt Recall@5 0,847 trên 287 câu. Phần lớn lỗi còn lại nằm ở lỗi sinh (2/3 số câu lỗi thời ở C4
   xảy ra khi khoản vàng đã có trong ngữ cảnh), nên cải thiện prompt hoặc mô hình có tác dụng hơn cải thiện truy xuất.

## 4. Lưu ý về số "trả lời đúng hiện hành" ở C4

Luật tự động đang chấm câu "Không đủ thông tin." là CORRECT_CURRENT khi đáp án vàng của câu có/không bắt đầu bằng "Không"
(`yes_no_polarity` chỉ đọc từ đầu tiên). Đã sửa ở PR #34 (merge 08/12): **SR, SR⁺ và tập 619 câu chấm tay
không đổi**, chỉ tỷ lệ đúng ở C4 giảm (Gemini 64,6 → 63,3%, Qwen 59,1 → 56,5%, Llama 41,6 → 30,8%; Qwen sau phân xử lại H0180 là 56,8%). Bảng ở mục 2 dùng nhãn hiện hành,
không đổi vì các câu B không phải dạng có/không.
