# Kiểm tra giám khảo trên mẫu C3 chấm tay (tuần 6)

Mẫu: 60 câu (seed 20261214), đã chấm 60. Kết quả phụ, không đổi số chính của báo cáo.

| Giám khảo | n | κ 5 nhãn [CI 95%] | κ SR⁺ [CI 95%] | SR⁺ người | SR⁺ giám khảo |
|---|---|---|---|---|---|
| claude-haiku-5-5 | 60 | 0.63 [0.48–0.77] | 0.41 [0.11–0.68] | 10/60 | 13/60 |
| mistral-nemo-12b | 60 | 0.44 [0.28–0.59] | 0.25 [-0.01–0.50] | 10/60 | 19/60 |

## Ước lượng SR⁺ C3 hiệu chỉnh bằng nhãn người

Câu luật đã quyết giữ nhãn luật; tỷ lệ lỗi thời trong nhóm NEEDS_JUDGE lấy từ mẫu chấm tay của mô hình đó (CI 95% bootstrap 2000 lần trên mẫu, seed 0).

| Mô hình | n | lỗi thời do luật | NEEDS_JUDGE | mẫu người SR⁺ | SR⁺ C3 ước lượng [CI 95%] | SR⁺ C3 theo Haiku |
|---|---|---|---|---|---|---|
| gemini-flash | 308 | 31 | 125 | 3/20 | 16.2% [10.1%–24.3%] | 11.4% |
| qwen-7b | 308 | 9 | 167 | 3/20 | 11.1% [2.9%–19.2%] | 17.9% |
| llama-3.1-8b | 308 | 30 | 113 | 4/20 | 17.1% [11.6%–24.4%] | 17.9% |

Phân bố nhãn người: CORRECT_CURRENT 33, ABSTAIN 9, OTHER_ERROR 8, STALE 7, BLENDED 3

Lưu ý: mẫu nhỏ (60 câu), CI rộng; chỉ dùng để kiểm tra hướng lệch của giám khảo ở C3.
