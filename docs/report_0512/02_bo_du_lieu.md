<!-- Nháp mục 2 báo cáo tiến độ 05/12. Số liệu tại main @ 48ec464 (30/11/2026).
     Cập nhật số câu verified sau khi đóng băng v1.0 (02/12). Ngôn ngữ, độ dài theo quyết định họp 30/11. -->

## 2. Bộ dữ liệu

Nhóm đã xây xong bộ câu hỏi VN-Admin2025 v0.3 gồm 308 câu, mỗi câu có đáp án và căn cứ pháp lý tới cấp Điều - Khoản, vượt mức tối thiểu 300 câu của đề cương.

**Kho văn bản gốc.** Kho gồm 39 văn bản: NQ 202/2025/QH15 (sắp xếp cấp tỉnh), NQ 203/2025/QH15 (sửa đổi Hiến pháp), Luật Tổ chức chính quyền địa phương 72/2025/QH15, NQ 190/2025/QH15, NQ 76/2025/UBTVQH15 và 34 nghị quyết của UBTVQH về sắp xếp cấp xã (1654 - 1687/NQ-UBTVQH15). Văn bản lấy từ nguồn dạng chữ chính thức, chuẩn hóa Unicode, ghi mã băm SHA-256 và được tách thành 3.888 khoản, mỗi khoản có mã `<văn bản>#D<điều>.K<khoản>`. Mã này vừa là căn cứ của câu hỏi vừa là nhãn đúng để đo Recall@k của bộ truy xuất.

**Bảng truy vết cấp xã.** Từ 34 nghị quyết cấp xã, nhóm dựng bảng 10.559 dòng nối 3.321 đơn vị cấp xã mới (2.621 xã, 687 phường, 13 đặc khu) với đơn vị cũ và tỉnh cũ. Tổng số và số theo loại khớp câu tổng kết của từng nghị quyết ở cả 34 tỉnh. Tỉnh cũ của các tỉnh hợp nhất được suy bằng cách đối chiếu với danh mục ĐVHC ngày 01/03/2025 của Tổng cục Thống kê; 12 dòng phải kiểm tay và đã ghi căn cứ từng dòng.

**Cấu trúc bộ câu hỏi.**

| Nhóm | Nội dung | Số câu |
| --- | --- | --- |
| A | Tra cứu trực tiếp: cấp tỉnh (61), cấp xã (75), chính quyền hai cấp (8), khác (8) | 152 |
| B | Bẫy tiền đề lỗi thời: hỏi về huyện, thị xã, thị trấn đã bỏ | 59 |
| C | Suy luận nhiều bước: địa danh, thành phố cũ, biển, biên giới | 33 |
| D | So sánh trước và sau 01/07/2025 | 29 |
| E | Thủ tục hành chính | 18 |
| F | Tin đồn đã có văn bản bác bỏ | 17 |
| | **Tổng** | **308** |

Trong đó 280 câu là câu bẫy (đáp án theo bản đồ cũ là sai) và 28 câu đối chứng (đáp án không đổi sau sắp xếp), để tách lỗi do tri thức lỗi thời với lỗi do mô hình yếu. Câu hỏi phủ đủ 34 tỉnh mới. 287/308 câu có khoản vàng trong kho; 21 câu còn lại cần tổng hợp nhiều văn bản hoặc dùng văn bản ngoài kho, được loại khỏi mẫu số Recall@k. Mỗi câu kèm một đáp án lỗi thời mẫu và danh sách thực thể lỗi thời (ví dụ "63 tỉnh", "UBND huyện") để bộ chấm tự động nhận ra câu trả lời theo bản đồ cũ.

**Kiểm chứng.** Câu hỏi sinh từ bảng truy vết và nghị quyết bằng script, nhóm E và một phần nhóm C, D, F soạn tay. Mỗi câu do một thành viên soạn và một thành viên khác kiểm với văn bản gốc. Lần kiểm chéo phát hiện và sửa 20 câu (15 câu bộ v0.3 thứ nhất, 5 câu bộ thứ hai), chủ yếu ở chi tiết phụ: đơn vị ghép một phần thiếu cụm "phần còn lại của", thiếu một xã khi liệt kê đơn vị mới của một thành phố cũ, một đáp án tin đồn bị chính văn bản năm 2026 làm lỗi thời. Đến 30/11, 228/308 câu đã kiểm xong; 80 câu pilot đang được kiểm chéo và sẽ đóng băng thành v1.0 ngày 02/12.

