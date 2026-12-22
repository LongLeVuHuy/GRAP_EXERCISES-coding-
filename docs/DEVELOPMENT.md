# Phát triển GraphJudge

[README](../README.md) · [Báo cáo QA](TEST_REPORT.md) · [OpenAPI khi chạy server](http://127.0.0.1:8787/docs)

## Chạy kiểm thử

Chạy setup.bat trước. Cần Docker Engine và image graphjudge:2 cho pytest tích hợp. Playwright dùng Google Chrome đã cài trên máy và khởi động server thử nghiệm ở cổng 8791.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
npm.cmd run build
npm.cmd test
```

Pytest dùng SQLite trong thư mục tạm. Playwright tạo tệp gj-qa-*.db riêng trong thư mục tạm của Windows. Ba ảnh hướng dẫn trong docs/images được chụp lại khi chạy trọn bộ Playwright. Kiểm tra thay đổi ảnh trước khi commit. Không đưa bản sao SQLite hoặc JSON lịch sử vào Git.

## Luồng thực thi

1. frontend/Workspace.tsx lưu nháp và gửi mã qua API cùng origin. backend/api.py lấy bộ test, trả ID công việc và cung cấp tiến độ. Client lấy kết quả cuối một lần qua GET /api/jobs/{id}.
2. backend/bank.py đăng ký bài và lấy chữ ký trực tiếp từ hàm Python. G01–G16 dùng problems/reference.py và problems/generator.py. EH dùng problems/eh. MST và MF dùng problems/advanced. Chỉ các hàm hỗ trợ liệt kê trong advanced.helpers được cấp cho bài tương ứng.
3. backend/engine.py kiểm tra AST và prototype. Docker chạy worker bằng user không phải root, tắt mạng, hệ thống tệp chỉ đọc, bỏ Linux capabilities, không mount ổ đĩa hay Docker socket. Một container chạy một lượt chấm. Mỗi test dùng tiến trình con riêng. Runner chỉ nhận code, tên hàm, giới hạn, hàm hỗ trợ được phép và từng input.
4. runner/wire.py bảo toàn dict với khóa số, set, tuple, list, bool, None và vô cực. backend/judge.py dùng validator ở host, kiểm tra trạng thái sau khi gọi hàm, chấm từng ca, tạo dữ liệu minh họa và loại dữ liệu nhạy cảm của nhóm Hidden trước khi ghi kết quả.
5. backend/db.py dùng SQLAlchemy và SQLite. Chỉ hai bảng đề và bộ test được cập nhật từ mã nguồn khi nạp ứng dụng. Trong chế độ thi, nháp gắn với ID phiên, server kiểm tra thời hạn, ẩn gợi ý và chặn truy cập lời giải.
6. problems/trace.py tạo chuỗi trạng thái từ thuật toán tham khảo. frontend/DryRun.tsx hiển thị sau xác nhận xem lời giải.

## Thêm bài

- Xem problems/eh/__init__.py và problems/advanced/__init__.py. Một module cung cấp problems, funcs, cases, generate, check, solution và validate. Mỗi ID là duy nhất. Đăng ký module trong backend/bank.py. Nếu bài cần hàm hỗ trợ, khai báo rõ danh sách và điều chỉnh provided.
- Metadata cần tiêu đề, nhóm, độ khó, prototype, mô tả, ràng buộc, ba ví dụ có giải thích, ba gợi ý và độ phức tạp. Đảm bảo ba ví dụ trùng ba ca đầu. Cập nhật frontend/ui.tsx khi thêm nhóm. Điều chỉnh đồ thị, mô phỏng và chẩn đoán nếu có kiểu dữ liệu mới.
- Thêm ca vào generator tương ứng. Mỗi ca có id, name, group, purpose, args và seed. args phải theo thứ tự prototype. Cập nhật version và trọng số nếu thay bộ đề. Kiểm tra tổng điểm bằng 100 và bổ sung kiểm thử hồi quy cho lỗi mục tiêu.
- Với nhiều đáp án, xác minh trực tiếp các điều kiện. Dùng oracle độc lập để kiểm tra giá trị tối ưu hoặc sự tồn tại của lời giải. Kiểm tra lời giải đúng, lời giải cố ý sai và trường hợp thiếu return trong Docker.

## Cấu hình

Chép .env.example thành .env rồi khởi động lại server để thay TIME_LIMIT, MEMORY_MB, OUTPUT_LIMIT hoặc CODE_LIMIT. Mặc định 1 giây mỗi test, 128 MiB mỗi container, 64 KiB code và 64 KiB đầu ra. Bộ nhớ có phần dự phòng cho tiến trình giám sát. Giới hạn đầu ra tính cả dữ liệu trả về và đối tượng đầu vào sau lời gọi. Sau khi sửa runner, dựng lại image bằng `docker build -t graphjudge:2 runner`. Sau khi sửa frontend, chạy `npm.cmd run build`.

## Các quyết định tương thích

Giữ mã và thứ tự chọn cạnh của G08, G11. MST02 chấp nhận mọi cây khung đạt trọng số tối ưu. Giữ quy định sửa tại chỗ ở G10 và G15. Bản mới yêu cầu chỉ nộp định nghĩa hàm và luôn cấm import. Tùy chọn import cũ trong SQLite không còn hiệu lực. Có thể sửa bản nháp cũ rồi nộp lại. Không tự chấm lại bài đã nộp.
