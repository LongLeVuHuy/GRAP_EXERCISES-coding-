from copy import deepcopy
from inspect import getsource, signature
from .data import cases, check, generate, unweighted
from .solvers import funcs, helpers, dependencies


def key(pid):
    return pid[:2] if pid[:2] in ("X4", "X5") else pid


def solution(pid):
    dep = dependencies.get(key(pid))
    return (getsource(dep) + "\n" if dep else "") + getsource(funcs[pid])


def provided(pid):
    return "\n\n".join(map(getsource, helpers.get(key(pid), [])))


def mock(rng):
    first = rng.choice(["T01", "T02"])
    return [
        first,
        rng.choice(["T04", "T05"]),
        "X3D" if first == "T01" else "X3B",
        rng.choice(["X4F", "X4D"]),
        rng.choice(["X5C", "X5B"]),
    ]


updates = {
    "D04": ["distance", "parent"],
    "D05": ["distance", "parent"],
    "D06": ["distance", "parent", "visited"],
}
metadata = {
    "T01": (
        "Duyệt theo chiều rộng (BFS)",
        "Dễ",
        "Trả về list các đỉnh theo thứ tự BFS từ start. Xét hàng xóm tăng dần, mỗi đỉnh đúng một lần, chỉ trong thành phần chứa start.",
        "O(V + E log V)",
        "Bắt đầu với start trong hàng đợi.|Đánh dấu ngay khi đưa vào hàng đợi.|Dùng sorted để giữ nguyên danh sách kề.",
    ),
    "T02": (
        "Duyệt theo chiều sâu (DFS)",
        "Dễ",
        "Trả về list thứ tự thăm lần đầu của DFS đệ quy từ start. Xét hàng xóm tăng dần và chỉ duyệt thành phần chứa start. Có thể dùng stack.",
        "O(V + E log V)",
        "Ghi đỉnh khi mới đến.|Đi sâu trước khi xét nhánh tiếp theo.|Nếu dùng stack, đẩy hàng xóm theo thứ tự giảm dần và đánh dấu khi lấy ra.",
    ),
    "T03": (
        "Kiểm tra liên thông",
        "Dễ",
        "Trả về True nếu mọi cặp đỉnh có đường nối, ngược lại trả về False. Tính cả đỉnh cô lập. Một đỉnh vẫn liên thông.",
        "O(V + E)",
        "Chọn một đỉnh bất kỳ.|Dùng BFS hoặc DFS để đánh dấu.|So số đỉnh đã thăm với số khóa.",
    ),
    "T04": (
        "Phân loại đồ thị Euler",
        "Trung bình",
        "Trả về số nguyên 2 nếu có chu trình Euler, 1 nếu chỉ có đường đi Euler mở, 0 nếu không có đường đi Euler. Bỏ qua đỉnh cô lập khi xét liên thông. Đồ thị không cạnh trả về 2.",
        "O(V + E)",
        "Lọc các đỉnh có cạnh.|Kiểm tra chúng thuộc cùng một thành phần.|Đếm số đỉnh bậc lẻ và xét các trường hợp 0, 2 và nhiều hơn.",
    ),
    "T05": (
        "Kiểm tra đường đi Euler",
        "Trung bình",
        "Trả về bool cho biết path có đi qua mỗi cạnh đúng một lần không. Cho phép lặp đỉnh và khép kín. Dãy rỗng hoặc chứa đỉnh lạ luôn sai. Nếu không có cạnh, chỉ chấp nhận đúng một đỉnh thuộc đồ thị.",
        "O(V + E + |path|)",
        "Kiểm tra đỉnh đầu.|Hai chiều là một cạnh, dùng frozenset.|So số cạnh đã dùng với nửa tổng bậc.",
    ),
    "D01": (
        "Tính chi phí đường đi",
        "Dễ",
        "Trả về tổng trọng số các cạnh liên tiếp trong path. Một đỉnh hợp lệ có chi phí 0. Trả về float('inf') nếu dãy rỗng, thiếu đỉnh hoặc thiếu cạnh đúng chiều.",
        "O(|path| + 1)",
        "Xét riêng dãy rỗng.|Kiểm tra đỉnh đầu.|Duyệt từng cặp liên tiếp, cho phép lặp đỉnh.",
    ),
    "D02": (
        "Khởi tạo Dijkstra",
        "Dễ",
        "Trả về tuple (distance, parent, visited). Mỗi dict có đủ đỉnh. Khoảng cách từ start đến chính nó bằng 0, các giá trị khác bằng float('inf'). Mọi cha đều là None và visited là set rỗng.",
        "O(V)",
        "Duyệt các khóa.|Dùng dict.fromkeys cho giá trị mặc định.|Tập rỗng là set().",
    ),
    "D03": (
        "Chọn đỉnh có khoảng cách nhỏ nhất",
        "Dễ",
        "Trả về đỉnh chưa chốt có khoảng cách hữu hạn nhỏ nhất, ưu tiên nhãn nhỏ hơn khi hòa. Trả về None nếu không còn ứng viên.",
        "O(V)",
        "Loại các đỉnh đã chốt.|Bỏ qua khoảng cách vô cực.|So sánh cặp (khoảng cách, nhãn).",
    ),
    "D04": (
        "Nới lỏng một cạnh",
        "Trung bình",
        "Nếu distance[u] + weight < distance[v], gán trực tiếp khoảng cách mới cho v, đặt parent[v] = u và trả về True. Nếu không, giữ nguyên cả hai dict và trả về False, kể cả khi hòa.",
        "O(1)",
        "Tính chi phí qua u.|So sánh bằng dấu <.|Cập nhật đồng thời khoảng cách và cha.",
    ),
    "D05": (
        "Nới lỏng các cạnh kề",
        "Trung bình",
        "Với mỗi cạnh u → v có v chưa chốt, nếu đi qua u ngắn hơn hẳn thì cập nhật trực tiếp distance[v] và parent[v] = u. Trả về số nguyên đếm các lần giảm. Có thể gọi relax_edge, hàm trả về bool.",
        "O(deg⁺(u))",
        "Duyệt graph[u].items().|Bỏ qua đỉnh đã chốt.|Mỗi lần relax_edge trả True thì tăng biến đếm.",
    ),
    "D06": (
        "Thực hiện một bước Dijkstra",
        "Trung bình",
        "Chọn đỉnh u chưa chốt có khoảng cách hữu hạn nhỏ nhất, hòa thì lấy nhãn nhỏ nhất. Nếu không có, giữ nguyên trạng thái và trả về None. Nếu có, thêm u vào visited, cập nhật distance và parent cho hàng xóm chưa chốt khi khoảng cách giảm nghiêm ngặt và trả về u.",
        "O(V + deg⁺(u))",
        "Gọi select_min_vertex.|Kiểm tra is None vì 0 là nhãn hợp lệ.|Chốt u rồi gọi relax_neighbors.",
    ),
    "D07": (
        "Khôi phục đường đi",
        "Trung bình",
        "Trả về list đường đi từ start đến end theo quan hệ cha, gồm cả hai đầu. Nếu trùng nhau trả [start]. Nếu không truy ngược về start được thì trả [].",
        "O(V)",
        "Bắt đầu tại end.|Đi ngược đến start hoặc None.|Đảo thứ tự nếu đã đến start.",
    ),
    "D08": (
        "Dijkstra từ một nguồn",
        "Khó",
        "Dùng Dijkstra trả về (distance, parent) với đủ khóa. Nguồn có khoảng cách 0, cha None. Đỉnh không tới được có khoảng cách float('inf'), cha None. Chốt đỉnh gần nhất, hòa thì lấy nhãn nhỏ nhất. Chỉ đổi cha khi khoảng cách giảm nghiêm ngặt và đỉnh chưa chốt.",
        "O(V² + E)",
        "Khởi tạo bằng initialize_dijkstra.|Lặp dijkstra_step đến khi trả về None.|Chỉ trả về hai dict.",
    ),
}
for pid, method in [("X3B", "BFS"), ("X3D", "DFS đệ quy")]:
    metadata[pid] = (
        method + " và đường Hamilton",
        "Trung bình",
        f"Trả về (order, valid). order là list thứ tự thăm lần đầu của {method} từ start, chỉ trong thành phần chứa start, xét hàng xóm tăng dần. valid là bool cho biết chính thứ tự đó có phải đường Hamilton của toàn đồ thị hay không. Một đỉnh hợp lệ.",
        "O(V + E log V)",
        "Duyệt từ nguồn.|Kiểm tra có đủ đỉnh.|Kiểm tra cạnh giữa từng cặp liên tiếp.",
    )
for pid, rule in [
    ("X4F", "Chỉ giữ các cạnh có trọng số ≤ limit."),
    ("X4D", "Bỏ cạnh trực tiếp giữa start và end nếu có."),
]:
    metadata[pid] = (
        "Đường ngắn nhất và hai cây khung",
        "Khó",
        rule
        + " Trên đồ thị mới, trả (d, P, K). d là khoảng cách Dijkstra từ start đến end, vô cực nếu không tới được. P và K là hai list bộ ba (u,v,w) theo thứ tự Prim từ start và Kruskal chọn cạnh. Prim đi từ trong ra ngoài cây, Kruskal ghi u < v. Cả hai ưu tiên (w,u,v) nhỏ nhất. Nếu không có cây khung, cả hai list rỗng, vẫn tính d. distances trả về (distance, parent), select_min_edge trả về cạnh hoặc None, get_sorted_edges trả về list cạnh, merge_components gộp tại chỗ và trả bool.",
        "O(VE + V² + E log E)",
        "Sao chép và lọc cả hai chiều.|Tính d độc lập với cây khung.|Dùng tập đỉnh cho Prim và dict thành phần cho Kruskal.",
    )
for pid, rule in [
    ("X5C", "Giới hạn sức chứa mỗi cung ở min(w, limit)."),
    ("X5B", "Loại bỏ cung trực tiếp source → sink nếu có, giữ chiều ngược lại."),
]:
    metadata[pid] = (
        "Luồng cực đại và biên lát cắt",
        "Khó",
        rule
        + " Trên mạng đã chỉnh, dùng Edmonds–Karp trả về (F, S, C). F là luồng cực đại. S là set các đỉnh tới được từ source theo cung dư dương sau khi kết thúc. C là list tăng dần các cặp (u,v) có sức chứa dương trong mạng đã chỉnh đi từ S ra ngoài. build_residual_graph tạo mạng dư, find_augmenting_path trả đường tăng theo BFS hoặc [], find_bottleneck trả nút thắt, update_residual cập nhật tại chỗ.",
        "O(VE² + V + E log E)",
        "Tạo mạng mới rồi dựng mạng dư.|Tăng luồng cho đến khi hết đường.|Tìm S trong mạng dư và liệt kê cung cắt từ mạng đã chỉnh.",
    )


def constraints(pid, params):
    rules = []
    if unweighted(pid):
        rules.append(
            "Đơn đồ thị vô hướng có ít nhất một đỉnh. graph là dict các list kề đối xứng, đủ khóa kể cả đỉnh cô lập."
        )
    elif "graph" in params:
        rules.append(
            (
                "Đồ thị vô hướng đối xứng."
                if pid.startswith("X4")
                else "Đồ thị có hướng."
            )
            + " 1–10 đỉnh, đủ khóa, không khuyên hay cạnh lặp. graph[u][v] là số nguyên không âm."
        )
    rules.append("Các nhãn cùng kiểu int hoặc str.")
    if "distance" in params:
        rules.append(
            "distance chứa khoảng cách nguyên không âm hoặc float('inf') cho từng đỉnh."
        )
    if "parent" in params:
        rules.append(
            "parent chứa cha của từng đỉnh, là một đỉnh hoặc None."
            + (" Không có chu trình." if pid == "D07" else "")
        )
    if "visited" in params:
        rules.append("visited là set các đỉnh đã chốt.")
    if "path" in params:
        rules.append("path là list có thể rỗng, lặp đỉnh hoặc chứa nhãn lạ.")
    if "weight" in params:
        rules.append("u và v là hai đỉnh phân biệt, weight là số nguyên không âm.")
    if "limit" in params:
        rules.append("limit là số nguyên không âm.")
    if "sink" in params:
        rules.append("source và sink là hai đỉnh phân biệt.")
    if "start" in params:
        rules.append(
            "start và end thuộc đồ thị, có thể trùng nhau."
            if "end" in params
            else "start thuộc đồ thị."
        )
    if pid in updates:
        rules.append(
            "Chỉ cập nhật trực tiếp "
            + ", ".join(updates[pid])
            + ". Ví dụ hiển thị trạng thái sau lời gọi bên dưới giá trị trả về."
        )
    return " ".join(rules)


def explain(pid, a, value, name):
    if pid == "T04":
        active = [v for v, row in a["graph"].items() if row]
        odd = [v for v in active if len(a["graph"][v]) % 2]
        return f"Có {len(active)} đỉnh có cạnh và {len(odd)} đỉnh bậc lẻ." + (
            " Các cạnh nằm ở nhiều thành phần." if value == 0 and len(odd) <= 2 else ""
        )
    if pid in ("T01", "T02", "T03", "X3B", "X3D"):
        return f"Từ {a.get('start',next(iter(a['graph'])))!r} đến được {len(funcs['T01'](a['graph'],a.get('start',next(iter(a['graph'])))))}/{len(a['graph'])} đỉnh."
    if pid == "T05":
        return (
            "Mỗi cạnh được dùng đúng một lần."
            if value
            else "Dãy không hợp lệ hoặc không dùng mỗi cạnh đúng một lần."
        )
    if pid == "D01":
        return (
            "Dãy rỗng hoặc thiếu đỉnh hay cạnh."
            if value == float("inf")
            else (
                "Cộng các trọng số theo chiều đi: "
                + " + ".join(
                    str(a["graph"][u][v]) for u, v in zip(a["path"], a["path"][1:])
                )
                if len(a["path"]) > 1
                else "Không cần đi qua cạnh nào."
            )
        )
    if pid == "D03":
        return (
            "Không còn ứng viên hữu hạn."
            if value is None
            else f"Khoảng cách nhỏ nhất chưa chốt là {a['distance'][value]}."
        )
    if pid == "D04":
        return (
            "Đường mới ngắn hơn nên đổi cả khoảng cách và cha."
            if value
            else "Khoảng cách không giảm nên giữ nguyên cả hai bảng."
        )
    if pid == "D05":
        return f"Có {value} đỉnh chưa chốt được giảm khoảng cách."
    if pid == "D06":
        return (
            "Không còn đỉnh để chốt."
            if value is None
            else f"Chốt {value!r} và xét các cạnh đi ra."
        )
    if pid == "D07":
        return (
            "Lần ngược qua các cha rồi đảo dãy."
            if value
            else "Không gặp nguồn khi lần theo cha từ đích."
        )
    if pid in ("D02", "D08"):
        return f"Nguồn {a['start']!r} có khoảng cách 0 và không có đỉnh cha."
    if pid.startswith("X4"):
        return f"Sau khi lọc, khoảng cách là {value[0]}. " + (
            "Đồ thị bị tách rời."
            if len(a["graph"]) > 1 and not value[1]
            else "Hai cây có cùng tổng trọng số."
        )
    return f"Tổng sức chứa qua lát cắt bằng luồng cực đại {value[0]}."


def describe(pid):
    fn = funcs[pid]
    title, difficulty, description, complexity, hints = metadata[pid]
    examples = []
    for c in cases(pid)[:3]:
        a = deepcopy(c["args"])
        value = fn(**a)
        examples.append(
            dict(
                input="\n".join(f"{k} = {v!r}" for k, v in c["args"].items()),
                expected=repr(value)
                + "".join(f"\n{k} = {a[k]!r}" for k in updates.get(pid, [])),
                explanation=explain(pid, a, value, c["name"]),
            )
        )
    return dict(
        id=pid,
        title=title,
        difficulty=difficulty,
        description=description,
        complexity=complexity,
        hints=hints.split("|"),
        group=(
            "Thi tổng hợp"
            if pid.startswith("X")
            else "Dijkstra" if pid.startswith("D") else "Duyệt đồ thị & Euler"
        ),
        function=fn.__name__,
        constraints=constraints(pid, signature(fn).parameters),
        helper_names=[
            f.__name__ + str(signature(f)) for f in helpers.get(key(pid), [])
        ],
        template=f"def {fn.__name__}{signature(fn)}:\n    pass\n",
        examples=examples,
    )


problems = {pid: describe(pid) for pid in funcs}
