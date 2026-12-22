TREE = "Đồ thị đơn vô hướng, mỗi cạnh có cùng trọng số nguyên ở cả hai chiều, có thể bằng 0 hoặc âm."
NETWORK = (
    "Mạng có hướng với sức chứa nguyên không âm. Cạnh ngược có thể có sức chứa khác."
)
EDGES = "edges là list các tuple (u, v, weight). Danh sách đề xuất có thể chứa cạnh sai, kể cả đỉnh ngoài đồ thị."
# Title, difficulty, statement, constraints, complexity, staged hints.
metadata = {
    "MST01": (
        "Validate Spanning Tree",
        "Trung bình",
        "Cho đồ thị graph và danh sách cạnh edges. Hãy kiểm tra xem các cạnh được đề xuất có tạo thành cây khung của graph hay không. Trả về True khi có đúng n − 1 cạnh khác nhau, tất cả đều tồn tại, đúng trọng số và nối được toàn bộ n đỉnh. Hai hướng của một cạnh được tính là một. Trả về False trong các trường hợp còn lại. Không cần tối thiểu hóa tổng trọng số. Nếu chỉ có một đỉnh, danh sách rỗng là một cây khung.",
        TREE + " " + EDGES,
        "Thời gian O(n + k), bộ nhớ O(n), với k là số cạnh đề xuất. Nếu k khác n − 1, dừng ngay.",
        [
            "Một đồ thị vô hướng liên thông với n − 1 cạnh phân biệt là cây.",
            "Kiểm tra cạnh rồi dựng danh sách kề chỉ từ edges. Duyệt từ một đỉnh bất kỳ.",
            "Nếu k ≠ n − 1 thì trả False. Thêm từng cạnh hợp lệ vào cả hai tập kề, từ chối cạnh lặp. Trả về kết quả so sánh số đỉnh BFS thăm được với n.",
        ],
    ),
    "MST02": (
        "Validate Minimum Spanning Tree",
        "Trung bình",
        "Cho graph và danh sách cạnh edges. Hãy trả về True nếu edges là một cây khung và có tổng trọng số nhỏ nhất trong mọi cây khung của graph. Nếu không, trả về False. Khi có nhiều cây tối ưu, chấp nhận tất cả, kể cả khi thứ tự hoặc hướng ghi cạnh khác nhau. Nếu graph không liên thông, kết quả luôn là False.",
        TREE
        + " "
        + EDGES
        + " Hàm kruskal(graph) trả về cặp (tổng trọng số, danh sách cạnh).",
        "Với các hàm được cung cấp, thời gian O(k + m log(m + 1) + n²), bộ nhớ O(n + m). Mỗi lần gộp thành phần quét tối đa n đỉnh.",
        [
            "Hai cây khung khác nhau vẫn có thể có cùng tổng trọng số nhỏ nhất.",
            "Dùng is_spanning_tree để loại phương án sai. Dùng kruskal để lấy giá trị tối ưu.",
            "Nếu edges không phải cây khung thì trả False. Lấy phần tử đầu trong kết quả Kruskal. So sánh giá trị đó với tổng các trọng số của edges.",
        ],
    ),
    "MST03": (
        "MST After Edge Removal",
        "Trung bình",
        'Hãy tính tổng trọng số nhỏ nhất của cây khung sau khi xóa cạnh nối u và v khỏi graph. Giữ lại tất cả các đỉnh. Nếu đồ thị sau khi xóa không còn cây khung, trả về float("inf"). Bạn phải giữ nguyên graph ban đầu.',
        TREE
        + ' Cạnh (u, v) luôn tồn tại. Hàm prim(graph, start) trả về (tổng trọng số, danh sách cạnh) hoặc (float("inf"), []) khi không liên thông.',
        "Thời gian O(n(n + m)), bộ nhớ O(n + m). Phiên bản Prim được cung cấp quét lại biên của cây sau mỗi lần thêm đỉnh.",
        [
            "Một cạnh có thể là cầu. Khi đó việc xóa nó làm mất kết nối.",
            "Sao chép từng dictionary con để đồ thị mới không chia sẻ dữ liệu với graph.",
            "Với mỗi đỉnh x, sao chép graph[x]. Xóa hai mục u → v và v → u. Gọi Prim từ u rồi lấy tổng trọng số.",
        ],
    ),
    "MF01": (
        "Residual Reachability",
        "Dễ",
        "Từ source, bạn có thể đến những đỉnh nào nếu chỉ đi theo chiều của cạnh có sức chứa dư dương? Hãy trả về một set gồm tất cả các đỉnh đó, kể cả source. Nếu không có cạnh nào đi được từ nguồn, trả về {source}.",
        NETWORK
        + " Đồ thị dư residual luôn có đủ hai hướng cho mỗi cặp kề, kể cả hướng có sức chứa 0. source thuộc đồ thị.",
        "Thời gian O(n + m), bộ nhớ O(n). Mỗi đỉnh được đưa vào hàng đợi tối đa một lần.",
        [
            "Một cạnh còn trong dictionary chưa chắc đi được.",
            "Duyệt BFS hoặc DFS từ nguồn và chỉ đi theo cạnh có sức chứa dư lớn hơn 0.",
            "Khởi tạo seen và hàng đợi với source. Lấy từng u, thêm v chưa thăm nếu residual[u][v] > 0. Trả về seen.",
        ],
    ),
    "MF02": (
        "Cut Capacity",
        "Dễ",
        "Cho mạng gốc graph và tập đỉnh S. Gọi T là tập các đỉnh còn lại. Hãy trả về tổng sức chứa của các cạnh đi từ S sang T. Không cộng cạnh đi từ T sang S hoặc cạnh có hai đầu nằm trong cùng một tập. Nếu không có cạnh đi từ S sang T, trả về 0.",
        NETWORK + " S là một set khác rỗng và không chứa tất cả các đỉnh.",
        "Thời gian O(n + m), bộ nhớ phụ O(1) khi kiểm tra trực tiếp v không thuộc S.",
        [
            "Lát cắt có hướng. Đổi vị trí S và T có thể làm thay đổi kết quả.",
            "Chỉ duyệt các đỉnh xuất phát thuộc S và giữ lại cạnh có đỉnh đích ở ngoài S.",
            "Đặt tổng bằng 0. Với mỗi u trong S và mỗi cạnh u → v, cộng graph[u][v] khi v không thuộc S. Trả về tổng.",
        ],
    ),
    "MF03": (
        "Minimum Cut",
        "Khó",
        "Hãy chia tập đỉnh của graph thành hai tập rời nhau S và T sao cho source thuộc S, sink thuộc T và tổng sức chứa các cạnh từ S sang T nhỏ nhất. Trả về tuple (S, T, capacity), trong đó S và T là set, hợp của chúng chứa đúng toàn bộ đỉnh, còn capacity là số nguyên tính trên mạng gốc. Chấp nhận mọi cách chia tối ưu, kể cả khi giá trị nhỏ nhất bằng 0.",
        NETWORK
        + " source và sink là hai đỉnh khác nhau trong graph. Hàm edmonds_karp(graph, source, sink) trả về (giá trị luồng cực đại, đồ thị dư cuối).",
        "Edmonds–Karp cần O(nm) lần tăng luồng. Với BFS sắp xếp đỉnh kề và sao chép đường đi, mỗi lượt tốn tối đa O(n² + m log n). Bộ nhớ O(n² + m).",
        [
            "Theo định lý luồng cực đại và lát cắt nhỏ nhất, hai giá trị tối ưu này bằng nhau.",
            "Dùng Edmonds–Karp rồi tìm các đỉnh còn đến được từ source trên đồ thị dư. Chúng tạo thành phía S.",
            "Lấy residual từ Edmonds–Karp. Đặt S bằng residual_reachable(residual, source), T bằng phần bù. Trả về hai tập cùng cut_capacity(graph, S).",
        ],
    ),
}
