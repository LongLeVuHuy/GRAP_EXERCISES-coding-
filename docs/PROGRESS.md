# Nhật ký triển khai

| Giai đoạn | Kết quả |
| --- | --- |
| 1. Kiểm kê | Xác định 16 bài cũ, API, runner, định dạng SQLite và chữ ký helper. Giữ kiến trúc và dữ liệu. |
| 2. Đề bài | Biên tập G01–G16. Thêm EH01–05, MST01–03, MF01–03 và metadata. |
| 3. Lời giải | Tách hàm hỗ trợ, validator và oracle cho bài có nhiều đáp án. |
| 4. Dữ liệu | Thêm 1.100 ca cố định trong 7 nhóm. Kiểm tra ràng buộc và số ca từng bài. |
| 5. Bộ chấm | Chấm 1 điểm mỗi ca mới, bảo toàn luật cũ, phản hồi tiếng Việt và ẩn dữ liệu nhóm Hidden. |
| 6. Giao diện | Thêm ba nhóm, các chữ ký hỗ trợ và chế độ đối chiếu. |
| 7. Mô phỏng | Thêm 11 quy trình tham khảo và điều khiển phát. |
| 8. Runner | Cập nhật image graphjudge:2, hạn chế built-in, áp dụng luật chỉ nộp hàm. |
| 9. Kiểm thử | Chạy pytest và Playwright. Đối chiếu dữ liệu SQLite sau nâng cấp. |
| 10. Bàn giao | Tổ chức lại thư mục, README có ảnh, tài liệu kỹ thuật và báo cáo kiểm thử. |

Xem [kết quả và hạn chế](TEST_REPORT.md).

## Mô phỏng và khởi động nhanh

Cả 27 bài có mô phỏng tương tác trực tiếp, dữ liệu tùy chỉnh và thanh điều khiển. Đã đối chiếu 800 ca cũ, chạy kiểm thử Python và trình duyệt, thử mở bản sao sạch với start.bat và xác nhận lần mở sau bỏ qua cài đặt. Hướng dẫn cài đặt, ảnh và báo cáo đã cập nhật.
