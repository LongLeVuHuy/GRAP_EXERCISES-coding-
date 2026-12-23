# Báo cáo kiểm thử GraphJudge

[README](../README.md) · [Cách chạy lại kiểm thử](DEVELOPMENT.md)

Đã chạy trên Windows với Python 3.12, Node.js 24, Chrome và Docker Desktop Linux. G01–G16 dùng bộ đề 1.1. Các bài mới dùng bộ đề 2.0.

| Kiểm tra | Kết quả |
| --- | --- |
| start.bat và build production | Thành công, TypeScript không báo lỗi |
| Pytest | 303 qua, 1 cảnh báo về Starlette TestClient và httpx |
| Playwright | 6 kịch bản qua ở 1366×768, 1600×1000, 1600×1400 và 2560×1600 |
| Lời giải tham khảo trong Docker | 47/47 bài luyện tập và 10/10 biến thể (gồm 4 biến thể lịch sử) đạt 100 điểm, tổng 4.900 test |
| Đột biến chương trình trong Docker | 12/12 phiên bản sai mới và 11/11 phiên bản sai cũ bị phát hiện |
| Dữ liệu cũ | Đối chiếu hai chiều 8 bảng người học trước và sau khởi động, không có hàng thay đổi |
| Kiểm tra ứng dụng | API trả về 47 bài, health xác nhận image Docker sẵn sàng |

## Kết quả theo bài

| Mã | Hàm | Số test | Điểm chuẩn |
| --- | --- | ---: | ---: |
| EH01 | is_euler_circuit | 100 | 100 |
| EH02 | is_hamiltonian_path | 100 | 100 |
| EH03 | is_hamiltonian_cycle | 100 | 100 |
| EH04 | find_euler_path | 100 | 100 |
| EH05 | find_hamiltonian_cycle | 100 | 100 |
| MST01 | is_spanning_tree | 100 | 100 |
| MST02 | is_minimum_spanning_tree | 100 | 100 |
| MST03 | mst_after_removal | 100 | 100 |
| MF01 | residual_reachable | 100 | 100 |
| MF02 | cut_capacity | 100 | 100 |
| MF03 | min_cut | 100 | 100 |
| T01–T05 | BFS, DFS, liên thông, Euler | 5 × 100 | 100 mỗi bài |
| D01–D08 | Các bước Dijkstra | 8 × 100 | 100 mỗi bài |
| B01–B07 | Nhãn đỉnh, tập hợp, tần suất, sắp xếp cạnh, stack và queue, danh sách kề, ma trận kề | 7 × 100 | 100 mỗi bài |
| XM1, XM2 | Cây khung với ràng buộc trọng số | 2 × 100 | 100 mỗi bài |
| XP1, XP2 | Đường đi và chu trình Euler, Hamilton | 2 × 100 | 100 mỗi bài |
| X3B, X3D (đề cũ) | Duyệt và kiểm tra Hamilton | 2 × 100 | 100 mỗi bài |
| X4F, X4D (đề cũ) | Dijkstra, Prim, Kruskal trên mạng đã lọc | 2 × 100 | 100 mỗi bài |
| X5C, X5B | Luồng cực đại và lát cắt nhỏ nhất | 2 × 100 | 100 mỗi bài |
| G01–G06 | Dijkstra | 6 × 50 | 100 mỗi bài |
| G07–G08 | Prim | 2 × 50 | 100 mỗi bài |
| G09–G11 | Kruskal | 3 × 50 | 100 mỗi bài |
| G12–G16 | Maximum Flow | 5 × 50 | 100 mỗi bài |

Mỗi bài mới dùng 3 Sample, 12 Basic, 20 Edge Cases, 20 Hidden, 25 Random, 10 Regression và 10 Stress. Mỗi test đúng được 1 điểm. Các bài cũ dùng 10 Basic, 10 Normal, 15 Edge Cases, 10 Random và 5 Challenge, mỗi test đúng 2 điểm. Stress Test do người học chạy riêng không tính điểm.

## Những gì đã kiểm tra

- Đối chiếu 1.100 ca mới với phép tính độc lập, trong đó dùng NetworkX kiểm tra biểu diễn đồ thị, cây khung và tính hợp lệ của đường đi. Kiểm tra hàng ma trận dùng chung tham chiếu, cạnh đảo chiều trùng lặp và yêu cầu dùng deque của B05.
- Kiểm tra thang điểm 2,5 + 2,5 + 2 + 1,5 + 1,5. Thử từng câu đạt tối đa trong khi bốn câu còn lại đạt 0, một đề đạt 8,1 và một đề đạt 10 điểm.

- Chạy mô phỏng code trong Docker với ví dụ đầu của 47 bài. Kiểm tra riêng BFS trả sai thứ tự, ngoại lệ giữa chừng, vòng lặp vô hạn, code sửa danh sách kề, hàm phụ và bảng khoảng cách sai. Trong giờ thi, API chặn mô phỏng code cá nhân.
- Kịch bản Playwright kiểm tra tô dòng Monaco, chọn biến, tua ngược, sửa code và chạy lại khi gặp KeyError. Đối chiếu số bài nộp trước và sau để xác nhận mô phỏng không ghi điểm.

- Kiểm tra tập đỉnh, điều kiện bậc, tính liên thông và từng cạnh của đường Euler. Dùng phép liệt kê cho chu trình Hamilton, đối chiếu cây nhỏ bằng vét cạn hoặc NetworkX, kiểm tra lát cắt bằng cách liệt kê các tập chứa nguồn và loại đích. Chấp nhận đường đi, chu trình và lát cắt tối ưu khác mẫu.
- Mỗi bài mới có kiểm thử thay đổi input, sai kiểu, thiếu return, ngoại lệ, lặp vô hạn, đệ quy vô hạn và import. Kiểm tra thời gian, bộ nhớ, đầu ra, cách ly trạng thái và dòng gây lỗi trong các bài kiểm thử runner.
- Phiên bản sai gồm bỏ cạnh cuối, đổi or thành and, đếm riêng hai hướng của cạnh, nhầm số đỉnh và số cạnh, quên cạnh khép chu trình, bỏ quay lui, bỏ kiểm tra liên thông, so danh sách cạnh MST, sao chép nông, duyệt cạnh dư bằng 0, cộng sai chiều và tính sức chứa trên mạng dư.
- Playwright nộp G01 sai rồi sửa đúng, tải lại, kiểm tra nháp, lịch sử, diff, stress, custom, G08, G11, G16 và thi thử. Kịch bản mở rộng nộp EH01, EH04, EH05, MST02, MST03, MF03, kiểm tra nhóm ẩn và các nút mô phỏng. Kịch bản thứ ba kiểm tra tạo cạnh, cài đặt, dashboard và giao diện sáng. Kịch bản thứ tư mở Mô phỏng trước khi xem lời giải ở đủ 47 bài, kiểm tra thanh bước, câu hỏi dự đoán, bảng khoảng cách, dữ liệu sửa tay và kết quả G01.
- Kiểm tra trực tiếp API mô phỏng của cả 141 ví dụ trên server cục bộ. Mỗi ví dụ có từ 2 đến 26 bước.
- G01–G16 được đối chiếu kết quả mô phỏng với lời giải chuẩn trên toàn bộ 800 ca. Kiểm tra riêng trạng thái component G10 và đồ thị dư G12, G15, G16. Có kiểm thử ngăn truy cập mô phỏng khi đang thi.
- Ở phiên bản 27 bài đã chạy `start.bat` trên bản sao chỉ chứa tệp Git, không có .venv, dist, node_modules và SQLite. Server trả 27 bài, Docker sẵn sàng. Sau khi dừng và mở lại, tệp trạng thái chuẩn bị không bị ghi lại và không có bước cài đặt lại.

- Đối chiếu BFS, DFS, liên thông, phân loại Euler, khoảng cách Dijkstra, trọng số cây khung và giá trị luồng với NetworkX. Kiểm tra trạng thái sau khi nới lỏng, trường hợp hòa khoảng cách, nhãn 0, cạnh lặp ngược chiều và riêng quyền nhập deque cho T01.
- Kiểm tra 1.040 tổ hợp đề, giới hạn 5 câu tại API và giao diện, nháp độc lập, chấm 5 lời giải chuẩn trong Docker và mở lại mô phỏng sau khi thi. Khởi động lại bằng `start.bat` và so sánh nội dung 8 bảng dữ liệu người dùng trước và sau khi chạy.

## Lỗi đã sửa trong lần mở rộng

- Bổ sung phản hồi dự phòng cho các mã bài mới khi chấm đáp án sai để tránh lỗi tra cứu ở D03–D06.

- ID test mới có ba chữ số từng bị đổi thành hai chữ số khi chấm. Bộ chấm hiện giữ ID từ generator.
- Các giả định cũ về 16 bài, 4 nhóm và dictionary trọng số gây sai khi mở rộng. Cập nhật giới hạn thi, danh mục, điểm và cách vẽ adjacency list.
- Ngăn lộ seed, input và đáp án qua kết quả của nhóm Hidden. Loại bỏ so sánh từng phần tử với một đáp án mẫu ở các bài chấp nhận nhiều đáp án.
- Tách SQLite thử nghiệm khỏi dữ liệu người dùng và khỏi thư mục Playwright tự dọn. Chờ Monaco Diff sẵn sàng trước khi đóng và vô hiệu hóa menu lề không cần thiết ở màn hình so sánh chỉ đọc. Chạy lại luồng đóng Diff rồi chuyển bài hai lần liên tiếp thành công.

## Giới hạn và hướng cải thiện

- Đây là công cụ cá nhân. Mã nguồn và generator có trong repo công khai. Ca ẩn được che khỏi giao diện và phản hồi chấm, không thể bảo mật tuyệt đối trước người sở hữu máy. Chưa kiểm thử xâm nhập hoặc kiểm định cho dịch vụ nhiều người dùng.
- AST và kết quả cuối không chứng minh được thuật toán đã sử dụng hoặc phát hiện hết hard-code và thay đổi được hoàn tác trước khi trả về. Thông tin chẩn đoán nguyên nhân chỉ mang tính gợi ý.
- Mô phỏng minh họa thuật toán tham khảo ở 47 bài. Câu hỏi dự đoán xuất hiện khi có một thay đổi đỉnh phù hợp. Thời gian học là ước lượng. Chưa thử toàn bộ tổ hợp trình duyệt, phiên thi thực dài 120 phút hoặc cài mới trên máy Windows hoàn toàn trống. Máy kiểm thử đã có Python, Node.js và Docker Desktop chạy ở chế độ Linux. Đã xác nhận các mã gói WinGet nhưng chưa cài lại ba phần mềm hệ thống trên máy mới.
- Có thể bổ sung kiểm thử CI trên Linux, chuyển TestClient sang thư viện được Starlette khuyến nghị và kiểm thử tự động luồng cài đặt trên máy ảo Windows sạch.
