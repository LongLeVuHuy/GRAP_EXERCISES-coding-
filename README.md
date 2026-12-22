# GraphJudge

**Luyện thuật toán đồ thị bằng Python trên Windows 11.** Chọn bài, viết hàm, chạy ví dụ rồi nộp để nhận điểm. Khi một test sai, bạn có thể xem điều kiện bị vi phạm, thử lại với dữ liệu riêng và so sánh hai lần nộp.

**27 bài** · **1.900 testcase** · **7 nhóm thuật toán** · Giao diện tiếng Việt · Chạy cục bộ

[Cài đặt](#cài-đặt) · [Bài tập](#bài-tập) · [Luyện tập](#luyện-tập) · [Sao lưu](#sao-lưu) · [Xử lý lỗi](#xử-lý-lỗi) · [Kiểm thử](docs/TEST_REPORT.md)

![Kho bài tập với bộ lọc theo thuật toán, độ khó và trạng thái](docs/images/library.png)

## Cài đặt

### 1. Chuẩn bị máy

| Phần mềm | Dùng để | Kiểm tra trong PowerShell |
| --- | --- | --- |
| [Git cho Windows](https://git-scm.com/download/win) | Tải mã nguồn | `git --version` |
| [Python 3.12](https://www.python.org/downloads/windows/) kèm Python Launcher | Chạy FastAPI và bộ chấm | `py -3.12 --version` |
| [Node.js 24](https://nodejs.org/) kèm npm | Build giao diện React | `node -v` và `npm.cmd -v` |
| [Docker Desktop](https://www.docker.com/products/docker-desktop/) với WSL 2 | Chạy bài làm trong Linux container | `docker info` |

Mở **Docker Desktop**, chọn Linux containers và chờ Docker Engine hoạt động. Cần Internet cho lần cài đầu. Sau đó có thể luyện tập offline với image đã tạo. Không cần tài khoản GraphJudge hay API key.

### 2. Tải và cài repo

Mở PowerShell tại thư mục bạn có quyền ghi và chạy lần lượt ba lệnh dưới đây.

```powershell
git clone https://github.com/LongLeVuHuy/GRAP_EXERCISES-coding-.git GraphJudge
cd GraphJudge
.\setup.bat
```

Nếu tải bằng **Code → Download ZIP**, hãy giải nén rồi nhấp đúp **setup.bat** trong thư mục chứa README này.

Script tạo môi trường Python riêng, cài dependencies theo phiên bản đã khóa, kiểm tra TypeScript, build giao diện, chép Monaco vào máy và dựng image `graphjudge:2`. Chờ thông báo **GraphJudge ready**.

### 3. Mở ứng dụng

```powershell
.\start.bat
```

Trình duyệt sẽ mở [http://127.0.0.1:8787](http://127.0.0.1:8787). Khi thấy **Docker sẵn sàng** ở góc trên bên phải, bạn có thể chạy code.

| Lần sử dụng | Thao tác |
| --- | --- |
| Mở lại | Mở Docker Desktop và nhấp đúp **start.bat** |
| Dừng server | Đợi chấm xong và nhấp đúp **stop.bat** |
| Cập nhật bản clone | Sao lưu, dừng server, chạy `git pull --ff-only`, sau đó chạy lại **setup.bat** và **start.bat** |

## Bài tập

| Nhóm | Mã | Nội dung |
| --- | --- | --- |
| Dijkstra | G01–G06 | Đường ngắn nhất, giới hạn khoảng cách, tìm đích và ma trận khoảng cách |
| Prim | G07–G08 | Chọn cạnh qua biên và dựng cây khung nhỏ nhất |
| Kruskal | G09–G11 | Sắp xếp cạnh, gộp thành phần và tránh chu trình |
| Maximum Flow | G12–G16 | Đồ thị dư, đường tăng luồng, nút thắt và Edmonds–Karp |
| Euler & Hamilton | EH01–EH05 | Kiểm tra đường đi, chu trình và tự tìm lời giải |
| Minimum Spanning Tree | MST01–MST03 | Kiểm tra cây khung, tính tối ưu và tác động khi xóa cạnh |
| Maximum Flow & Minimum Cut | MF01–MF03 | Tập đỉnh đến được, sức chứa lát cắt và lát cắt nhỏ nhất |

Mới học Euler và Hamilton? Bắt đầu với **EH01** rồi chuyển sang **EH02**. Quan sát điều gì được phép lặp lại khi đề yêu cầu đi qua từng cạnh hoặc từng đỉnh.

## Luyện tập

1. Vào **Kho bài tập**, tìm mã hoặc chọn thẻ thuật toán. Nhấn ngôi sao để đánh dấu bài cần ôn.
2. Đọc đề và giữ nguyên tên hàm, tên tham số, thứ tự tham số. Chỉ nộp định nghĩa hàm. Dùng `return` để trả kết quả. Không dùng `import`, `input()` hoặc `print()`. Giữ nguyên dữ liệu đầu vào, trừ G10 và G15 yêu cầu cập nhật tại chỗ.
3. Nhấn **Run Code** để chạy ba ví dụ. Nhấn **Submit** khi muốn chấm toàn bộ đề.
4. Trong **Kết quả**, chọn bộ lọc **Sai** và mở một dòng công khai. Đối chiếu input, kết quả và phản hồi. Chọn **Run This Test** để thử lại hoặc **Add to Custom Tests** để giữ ca đó.
5. Dùng **Lịch sử** trong bài để khôi phục code cũ hoặc đánh dấu hai lần nộp và xem phần khác biệt.

![Đề G01, trình soạn thảo Python và bảng chấm một bài cố tình trả về sai kiểu](docs/images/workspace.png)

| Phím tắt | Tác dụng |
| --- | --- |
| Ctrl + Enter | Chạy ví dụ |
| Ctrl + Shift + Enter | Nộp bài khi luyện tập |
| Ctrl + S | Lưu ngay bản nháp của bài hiện tại |
| Ctrl + H | Tìm và thay thế trong editor |

### Gợi ý và mô phỏng

Trong **Gợi ý**, mở từng cấp từ ý tưởng đến mã giả. Muốn tự kiểm tra cách suy luận, chọn **Xem lời giải** và xác nhận. Với 11 bài EH, MST và MF, chọn ví dụ, thay đổi tốc độ, bấm **Tiếp**, **Trước**, **Tự chạy**, **Tạm dừng** hoặc **Đặt lại**.

Các bước mô phỏng thuộc thuật toán tham khảo. Bài làm của bạn có thể thực hiện theo thứ tự khác.

![Mô phỏng MF03 với đường tăng luồng, sức chứa dư và điều khiển từng bước](docs/images/dry-run.png)

### Test riêng và cách tính điểm

Trong **Custom Test**, nhập từng phép gán bằng Python literal. Chẳng hạn, với EH02, thử bỏ cạnh nối hai đỉnh liên tiếp rồi xem kết quả thay đổi thế nào.

```python
graph = {1: [2], 2: [1, 3], 3: [2]}
path = [1, 2, 3]
```

**Visual Mode** cho phép nhấp nền để thêm đỉnh và kéo giữa hai đỉnh để tạo cạnh. Chỉnh lại tham số bằng văn bản nếu cần. **Stress Test** sinh 100, 500 hoặc 1.000 test riêng. Các lần thử này không thay đổi điểm chính thức.

- G01–G16 có 50 test mỗi bài, mỗi test 2 điểm. Các bài mới có 100 test mỗi bài, mỗi test 1 điểm. Xem [phân bố điểm và kết quả QA](docs/TEST_REPORT.md).
- Ca ẩn chỉ công bố trạng thái và tài nguyên sử dụng. Với bài có nhiều đáp án, một kết quả khác ví dụ vẫn có thể đúng. G08 và G11 có quy tắc ưu tiên và thứ tự chọn cạnh riêng.
- MST02, MST03 và MF03 có sẵn hàm hỗ trợ. Xem chữ ký trong đề và gọi trực tiếp.
- **Thi thử** cho phép tự chọn hoặc bốc bài. Chỉ chạy ví dụ trong giờ thi. Hết giờ, server chấm các bản nháp đã lưu. Đồng hồ vẫn chạy sau khi tải lại trang. Nếu server đã tắt, việc chấm sẽ tiếp tục khi mở lại.

## Sao lưu

**Cài đặt → Sao lưu JSON** lưu lịch sử, kết quả, nháp, bài đánh dấu và các cài đặt. Để khôi phục, chọn đúng tệp JSON ở cùng trang và xác nhận. Thao tác này thay thế dữ liệu hiện tại. Nên tạo một bản sao trước khi khôi phục.

Dữ liệu nằm trong `graphjudge.db` tại thư mục gốc. Muốn chép cả SQLite, hãy dừng server trước. Dữ liệu học tập và tệp cấu hình riêng được loại khỏi Git.

## Xử lý lỗi

| Hiện tượng | Cách xử lý |
| --- | --- |
| Windows không nhận lệnh py | Cài Python 3.12 với Python Launcher, mở lại PowerShell và thử `py -3.12 --version` |
| Trang báo Docker chưa sẵn sàng hoặc JE | Mở Docker Desktop, chạy `docker info` và `docker image inspect graphjudge:2`. Nếu thiếu image, chạy `docker build -t graphjudge:2 runner` rồi tải lại |
| Trình duyệt không mở | Kiểm tra [health](http://127.0.0.1:8787/api/health), cổng 8787 và server.log. Dùng stop.bat rồi start.bat |
| Editor trống | Chạy `npm.cmd run build`, mở trang qua server và bấm Ctrl + F5 |
| Lỗi PE, IT hoặc IM | Kiểm tra lần lượt prototype, kiểu trả về và thay đổi dữ liệu đầu vào |
| Hết giờ thi khi Docker đang tắt | Khởi động lại Docker Desktop rồi chọn **Chấm lại** |

## Cấu trúc repo

```text
GraphJudge/
├── backend/       API, SQLite, điều phối runner, tính điểm và phản hồi
├── frontend/      React, Monaco, biểu đồ, kết quả và mô phỏng
├── problems/      Đề, generator, lời giải, validator và các bước minh họa
│   ├── g01_…      16 thư mục đề G01–G16
│   ├── eh/        Euler và Hamilton
│   └── advanced/  MST và Maximum Flow & Minimum Cut
├── runner/        Dockerfile, tiến trình Linux và mã hóa kiểu Python
├── scripts/       Công cụ đóng gói tài nguyên offline
├── tests/         Pytest và Playwright
├── docs/          Hướng dẫn phát triển, báo cáo kiểm thử và ảnh minh họa
└── setup.bat · start.bat · stop.bat
```

Xem [hướng dẫn phát triển](docs/DEVELOPMENT.md) để chạy test, thêm bài và cấu hình giới hạn. GraphJudge phục vụ một người dùng trên localhost. Mã nguồn công khai bao gồm generator và lời giải, vì vậy bộ test ẩn phù hợp cho tự luyện. Không triển khai trực tiếp lên Internet để tổ chức thi có yêu cầu chống gian lận.
