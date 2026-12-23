# GraphJudge

**47 bài tập · 47 mô phỏng tương tác · 3.900 ca kiểm thử luyện tập · 1.040 tổ hợp đề thi · Python · Windows 11**

Chào bạn, mình là **Long**, đến từ Khoa Công nghệ Thông tin, Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM. GraphJudge là dự án mình làm theo cách *vibe coding* để hỗ trợ việc học Lý thuyết đồ thị. Mình muốn có một nơi để vừa viết Python, vừa nhìn thấy thuật toán thay đổi đồ thị sau mỗi bước. Hy vọng bạn cũng sẽ dùng nó để thử một ý tưởng, tìm ra chỗ sai và tự giải thích vì sao lời giải đúng.

[**Tải GraphJudge cho Windows (.zip)**](https://github.com/LongLeVuHuy/GRAP_EXERCISES-coding-/archive/refs/heads/main.zip) · [Cách chạy](#cài-đặt) · [Thử mô phỏng](#mô-phỏng-tương-tác) · [Bài tập](#bài-tập) · [Thi thử](#thi-thử) · [Sao lưu](#sao-lưu) · [Xử lý lỗi](#xử-lý-lỗi)

## Cài đặt

### Giải nén rồi nhấp đúp `start.bat`

1. **Tải ZIP** bằng nút ở trên hoặc chọn **Code → Download ZIP** trên GitHub.
2. Nhấp phải tệp ZIP, chọn **Extract All…** và mở thư mục chứa `README.md`. Đừng chạy trực tiếp bên trong tệp ZIP.
3. Nhấp đúp **`start.bat`**. Lần đầu cần Internet. Khi được hỏi cài phần mềm còn thiếu, chọn **Y** nếu bạn đồng ý. Đợi trình duyệt mở [GraphJudge trên máy bạn](http://127.0.0.1:8787).

**Những lần sau chỉ cần mở `start.bat`.** Khi học xong, nhấp đúp `stop.bat` để dừng server. Không cần tài khoản, API key hay chạy lệnh trong terminal.

> **Muốn thử ngay?** Chọn **G01 → Mô phỏng → Ví dụ 2**. Bạn có thể đọc đề và xem mô phỏng ngay cả khi Docker chưa chạy. Để chạy bài Python, hãy đợi góc trên bên phải báo **Docker sẵn sàng**.

![Kho bài tập với bộ lọc theo thuật toán, độ khó và trạng thái](docs/images/library.png)

<details>
<summary><b>Lần đầu cài Docker trên Windows 11</b></summary>

GraphJudge dùng **Docker Desktop** để chạy bài Python trong Linux container. Gói này có sẵn Docker CLI và Docker Engine. Chỉ tải CLI thì chưa đủ để chấm bài.

1. Nếu `start.bat` đề nghị cài Docker Desktop qua WinGet, chọn **Y**. Bạn cũng có thể [tải trực tiếp Docker Desktop từ Docker](https://docs.docker.com/desktop/setup/install/windows-install/). Chọn đúng bản cho CPU của máy, thường là **Windows x86_64**.
2. Mở trình cài đặt, dùng **WSL 2** cho Linux containers. Xác nhận quyền quản trị hoặc khởi động lại nếu Windows yêu cầu.
3. Mở Docker Desktop lần đầu, đọc và xác nhận điều khoản nếu đồng ý. Chờ Docker Engine chạy. Nếu Docker yêu cầu cập nhật WSL, làm theo [hướng dẫn WSL của Microsoft](https://learn.microsoft.com/windows/wsl/install) và khởi động lại nếu được nhắc.
4. Nếu vừa khởi động lại hoặc GraphJudge vẫn báo chưa sẵn sàng, nhấp đúp `start.bat` một lần nữa.

</details>

<details>
<summary><b>Nếu máy thiếu WinGet, Python hoặc Node.js</b></summary>

Script dùng [WinGet](https://learn.microsoft.com/windows/package-manager/winget/install) để đề nghị cài phần mềm còn thiếu. Nếu WinGet không có trên máy, cài [Python 3.12 kèm Python Launcher](https://www.python.org/downloads/windows/), [Node.js LTS](https://nodejs.org/) và Docker Desktop rồi mở lại `start.bat`. Môi trường đã kiểm thử dùng Python 3.12 và Node.js 24.

Lần chạy đầu tạo môi trường Python riêng, cài thư viện, build giao diện và dựng image chấm bài. Lần sau script kiểm tra thay đổi để chỉ làm lại phần cần thiết. Khi đã cài đủ và còn image cục bộ, bạn có thể luyện offline. Dùng `setup.bat` nếu cần dựng lại toàn bộ.

</details>

<details>
<summary><b>Nếu bạn dùng Git</b></summary>

```powershell
git clone https://github.com/LongLeVuHuy/GRAP_EXERCISES-coding-.git GraphJudge
cd GraphJudge
.\start.bat
```

Khi cập nhật, hãy sao lưu dữ liệu, chạy `stop.bat`, sau đó `git pull --ff-only` và mở lại `start.bat`. Nếu chuyển sang bản ZIP mới, dùng tính năng sao lưu và khôi phục JSON để mang theo tiến độ.

</details>

## Mô phỏng tương tác

### Chạy từng bước theo code của bạn

Mở một bài luyện tập, viết Python ở khung bên phải, chọn **Mô phỏng → Chạy code của tôi**. Chọn một trong ba ví dụ hoặc dữ liệu từ **Tự tạo**. Bạn có thể thử ngay cả khi chưa giải xong bài. Lần chạy này không tính điểm và không ghi vào lịch sử nộp bài.

Thử đoạn code cố tình thiếu bước duyệt tiếp ở **T01**, với ví dụ 1.

```python
def bfs(graph, start):
    route = [start]
    for v in graph[start]:
        route.append(v)
    return route
```

1. Chọn `route` ở ô **Đỉnh** rồi bấm **Tiếp**. Dòng tô vàng sắp được chạy. Mỗi bước cho biết biến nào vừa đổi.
2. Ở bước 5, `v` là `'B'` và `route` đang là `['A', 'C']`. Bấm **Tiếp** để thấy B được thêm vào. Vì sao C lại đứng trước B? Vì sao D, E và F không xuất hiện?
3. Chọn **Lời giải mẫu** để đối chiếu. Sửa code rồi nhấn **Chạy lại code của tôi** trên cùng dữ liệu. Với Dijkstra, thử chọn `distance` hoặc `parent` ở ô **Bảng**.

<p align="center"><img src="docs/images/playback.png" width="480" alt="Chạy từng dòng BFS chưa hoàn chỉnh, tô A và C theo biến route"></p>

GraphJudge chạy code trong Docker và ghi các dòng Python thực sự được thực thi. Màu đỉnh và cạnh được suy ra từ tên và cấu trúc biến. Bạn có thể tự chọn biến để tô đỉnh và bảng giá trị. Nếu thuật toán dùng cấu trúc lạ, hãy đối chiếu với bảng biến và dòng Python.

Code vẫn cần đúng cú pháp, chữ ký hàm và quy tắc chạy của bài. Khi gặp ngoại lệ hoặc quá thời gian, bạn có thể xem lại các bước đã ghi. Mỗi lần chạy ghi tối đa 600 sự kiện và có giới hạn dung lượng. Dữ liệu quá lớn có thể được rút gọn. Nếu bản ghi bị cắt, hãy thử đồ thị nhỏ hơn.

### Theo dõi lời giải mẫu

**Thử một câu hỏi nhỏ ở G01.** Từ đỉnh 1 đến đỉnh 3 có cạnh đi thẳng trọng số 8. Nếu đi qua đỉnh 2, hai cạnh có trọng số 2 và 3. Khi nào Dijkstra phát hiện đường đi ngắn hơn?

1. Mở **G01 → Mô phỏng → Ví dụ 2**. Bấm **Tiếp** đến khi khoảng cách tới đỉnh 3 bằng 8.
2. Bật **Tự dự đoán bước tiếp theo**. Khi có câu hỏi, chọn đỉnh bạn nghĩ sẽ đổi trạng thái rồi kiểm tra phản hồi.
3. Bấm vào đỉnh 3 và theo dõi khoảng cách giảm từ 8 xuống 5. Kéo thanh bước để xem lại phép cập nhật. Bạn cũng có thể kéo đỉnh, phóng to và bấm vào cạnh để xem trọng số.
4. Mở **Thay đổi dữ liệu mô phỏng**, đổi trọng số cạnh trực tiếp từ 8 thành 4 rồi chọn **Chạy lại mô phỏng**. Lần này đường nào ngắn hơn?

<p align="center"><img src="docs/images/dijkstra.png" width="520" alt="Dijkstra đang xét cạnh 1 đến 3, bảng khoảng cách và thanh điều khiển từng bước"></p>

| Muốn quan sát | Hãy thử |
| --- | --- |
| Đỉnh vừa được chốt và khoảng cách tạm thời | G01–G06, đặc biệt là ma trận ở G05 |
| Cạnh được chọn, cạnh bị loại và mã thành phần | G07–G11 |
| Đường tăng luồng và thay đổi sức chứa hai chiều | G12–G16 |
| Các cạnh đã đi qua hoặc bước quay lui | EH01–EH05 |
| Tính liên thông sau khi xóa cạnh | MST03 |
| Phân hoạch hai phía của lát cắt | MF03 |

Cả 47 bài đều có tab **Mô phỏng** trong chế độ luyện tập. Bạn có thể chọn ba ví dụ có sẵn hoặc dùng dữ liệu từ tab **Tự tạo**. Chọn **Lời giải mẫu** hoặc **Chạy code của tôi** để so sánh trên cùng input. Trong giờ thi, tính năng này được ẩn.

## Bài tập

| Nhóm | Mã | Nội dung |
| --- | --- | --- |
| Lý thuyết đồ thị | B01–B07 | Loại nhãn trùng, phép toán tập hợp, đếm tần suất, sắp xếp cạnh, stack và queue, danh sách kề và ma trận kề |
| Duyệt đồ thị & Euler | T01–T05 | BFS, DFS, kiểm tra liên thông, phân loại đồ thị Euler và kiểm tra đường đi Euler |
| Dijkstra cơ bản | D01–D08 | Chi phí đường đi, khởi tạo, chọn đỉnh, nới lỏng, chạy một bước, truy vết và ghép thành thuật toán hoàn chỉnh |
| Dijkstra | G01–G06 | Đường ngắn nhất, giới hạn khoảng cách, tìm đích và ma trận khoảng cách |
| Prim | G07–G08 | Chọn cạnh qua biên và dựng cây khung nhỏ nhất |
| Kruskal | G09–G11 | Sắp xếp cạnh, gộp thành phần và tránh chu trình |
| Maximum Flow | G12–G16 | Đồ thị dư, đường tăng luồng, nút thắt và Edmonds–Karp |
| Euler & Hamilton | EH01–EH05 | Kiểm tra đường đi, chu trình và tự tìm lời giải |
| Minimum Spanning Tree | MST01–MST03 | Kiểm tra cây khung, tính tối ưu và tác động khi xóa cạnh |
| Maximum Flow & Minimum Cut | MF01–MF03 | Tập đỉnh đến được, sức chứa lát cắt và lát cắt nhỏ nhất |

**Mới bắt đầu?** Làm B01–B03 để luyện cách xử lý nhãn, B04 để sắp xếp cạnh, rồi B05 để so sánh ngăn xếp và hàng đợi. B05 yêu cầu dùng `list` và `collections.deque`. Với B06–B07, thử giữ nguyên danh sách cạnh và đổi thứ tự đỉnh. Quan sát hàng nào của ma trận thay đổi.

Mới học Euler và Hamilton? Bắt đầu với **EH01** rồi chuyển sang **EH02**. Quan sát điều gì được phép lặp lại khi đề yêu cầu đi qua từng cạnh hoặc từng đỉnh.

## Luyện tập

1. Vào **Kho bài tập**, tìm mã hoặc chọn thẻ thuật toán. Nhấn ngôi sao để đánh dấu bài cần ôn.
2. Đọc đề và giữ nguyên tên hàm, tên tham số, thứ tự tham số. Chỉ nộp định nghĩa hàm. Dùng `return` để trả kết quả. Không dùng `input()` hoặc `print()`. Chỉ T01 và B05 cho phép `from collections import deque`, kể cả khi đặt bí danh. Giữ nguyên đầu vào trừ khi đề yêu cầu cập nhật tại chỗ ở D04–D06, G10 hoặc G15.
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

### Gợi ý và lời giải

Trong **Gợi ý**, mở từng cấp từ ý tưởng đến mã giả. Khi muốn đối chiếu, chọn **Xem lời giải** và xác nhận. Bên dưới lời giải có phân tích độ phức tạp và mô phỏng từng bước. Dùng **Tự chạy** để phát liên tục, thay đổi tốc độ hoặc tạm dừng khi cần xem kỹ.

<p align="center"><img src="docs/images/dry-run.png" width="520" alt="Mô phỏng MF03 với đường tăng luồng, sức chứa dư và điều khiển từng bước"></p>

### Test riêng và cách tính điểm

Trong **Custom Test**, nhập từng phép gán bằng Python literal. Chẳng hạn, với EH02, thử bỏ cạnh nối hai đỉnh liên tiếp rồi xem kết quả thay đổi thế nào.

```python
graph = {1: [2], 2: [1, 3], 3: [2]}
path = [1, 2, 3]
```

**Visual Mode** cho phép nhấp nền để thêm đỉnh và kéo giữa hai đỉnh để tạo cạnh. Chỉnh lại tham số bằng văn bản nếu cần. **Stress Test** sinh 100, 500 hoặc 1.000 test riêng. Các lần thử này không thay đổi điểm chính thức.

- G01–G16 có 50 test mỗi bài, mỗi test 2 điểm. Các bài mới có 100 test mỗi bài, mỗi test 1 điểm. Xem [phân bố điểm và kết quả QA](docs/TEST_REPORT.md).
- Ca ẩn chỉ công bố trạng thái và tài nguyên sử dụng. Với bài có nhiều đáp án, một kết quả khác ví dụ vẫn có thể đúng. G08 và G11 có quy tắc ưu tiên và thứ tự chọn cạnh riêng.
- D05, D06, D08, MST02, MST03 và MF03 có sẵn hàm hỗ trợ. Xem chữ ký trong đề và gọi trực tiếp.
- Với D03–D06, có thể nhập `float("inf")` hoặc `inf` trong bảng `distance` của test riêng. Trong mã Python, hãy dùng `float("inf")`. D04–D06 chấm cả giá trị trả về và trạng thái sau khi gọi hàm. Ví dụ, D04 chỉ trả về `True` hoặc `False`, dù bảng kết quả còn hiển thị `distance` và `parent`.

## Thi thử

Chọn **Thi thử → Đề tổng hợp**, đặt thời gian từ 30 đến 120 phút rồi nhấn **Bắt đầu thi**. Mặc định là 90 phút. Mỗi đề có đúng **2 câu giữ nguyên từ kho ôn tập và 3 câu biến thể**. Hệ thống bốc ngẫu nhiên trong 1.040 tổ hợp, nên bạn có thể gặp lại một đề.

![Màn hình chọn đề thi tổng hợp và thời lượng](docs/images/mock.png)

| Câu | Nội dung | Độ khó | Điểm | Nguồn |
| ---: | --- | --- | ---: | --- |
| 1 | Lý thuyết đồ thị | Dễ | 2.5 | Giữ nguyên một bài B01–B07 hoặc T01–T03 |
| 2 | Đường đi ngắn nhất | Dễ – Trung bình | 2.5 | Giữ nguyên một bài D01–D07 hoặc G01–G06 |
| 3 | Cây khung nhỏ nhất | Trung bình | 2.0 | Tìm cây khung khi giới hạn hoặc cấm một mức trọng số |
| 4 | Đường đi và chu trình | Khá | 1.5 | Kiểm tra đồng thời điều kiện Euler và Hamilton cho đường đi hoặc chu trình |
| 5 | Luồng cực đại | Khó | 1.5 | Giới hạn sức chứa hoặc bỏ cung trực tiếp, tìm luồng cực đại và lát cắt nhỏ nhất |
| | **Tổng điểm** | | **10.0** | |

**Trong giờ thi**, dùng danh sách mã câu ở đầu trang để chuyển bài. Mỗi câu có nháp riêng. Bạn chỉ được chạy ba ví dụ. Gợi ý, lời giải và mô phỏng được ẩn. Đồng hồ vẫn chạy khi tải lại trang. Khi hết giờ, máy chủ chấm bản nháp đã lưu. Nếu máy chủ đang tắt, việc chấm sẽ tiếp tục khi mở lại.

**Sau khi nộp**, mỗi câu nhận số điểm bằng điểm tối đa nhân với tỉ lệ test đúng. Nếu năm câu lần lượt đạt 100%, 100%, 80%, 60% và 40%, tổng điểm là **2,5 + 2,5 + 1,6 + 0,9 + 0,6 = 8,1/10**. Mở **Thi thử** để xem điểm từng câu và nhấn vào câu muốn xem lại. Các phiên thi trước lần cập nhật này giữ nguyên cách tính điểm cũ.

Nếu chỉ muốn ôn một chủ đề, chọn **Tự chọn** rồi đánh dấu từ 1 đến 5 bài. Để trống danh sách và chọn số lượng để bốc ngẫu nhiên trong nhóm. Chỉ **Đề tổng hợp** bảo đảm bao quát tất cả các nhóm kiến thức.

## Sao lưu

**Cài đặt → Sao lưu JSON** lưu lịch sử, kết quả, nháp, bài đánh dấu và các cài đặt. Để khôi phục, chọn đúng tệp JSON ở cùng trang và xác nhận. Thao tác này thay thế dữ liệu hiện tại. Nên tạo một bản sao trước khi khôi phục.

Dữ liệu nằm trong `graphjudge.db` tại thư mục gốc. Muốn chép cả SQLite, hãy dừng server trước. Dữ liệu học tập và tệp cấu hình riêng được loại khỏi Git.

## Xử lý lỗi

| Hiện tượng | Cách xử lý |
| --- | --- |
| Windows không nhận lệnh py | Cài Python 3.12 với Python Launcher, mở lại PowerShell và thử `py -3.12 --version` |
| Trang báo Docker chưa sẵn sàng hoặc JE | Mở Docker Desktop, chạy `docker info` và `docker image inspect graphjudge:2`. Nếu thiếu image, mở lại `start.bat` để tự dựng |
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
│   ├── advanced/  MST và Maximum Flow & Minimum Cut
│   ├── basics/    B01–B07 và biến thể cây khung, đường đi và chu trình
│   └── foundations/  Duyệt đồ thị, Euler, Dijkstra và biến thể thi thử
├── runner/        Dockerfile, tiến trình Linux và mã hóa kiểu Python
├── scripts/       Khởi động, chuẩn bị thư viện và đóng gói tài nguyên offline
├── tests/         Pytest và Playwright
├── docs/          Hướng dẫn phát triển, báo cáo kiểm thử và ảnh minh họa
└── setup.bat · start.bat · stop.bat
```

Xem [hướng dẫn phát triển](docs/DEVELOPMENT.md) để chạy test, thêm bài và cấu hình giới hạn. GraphJudge phục vụ một người dùng trên localhost. Mã nguồn công khai bao gồm generator và lời giải, vì vậy bộ test ẩn phù hợp cho tự luyện. Không triển khai trực tiếp lên Internet để tổ chức thi có yêu cầu chống gian lận.
