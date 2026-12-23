from inspect import getsource, signature
from .data import cases, generate, check, examples
from .solvers import funcs, tree_cost, classify_walk


def solution(pid):
    dep = tree_cost if pid.startswith("XM") else classify_walk if pid == "XP2" else None
    return (getsource(dep) + "\n" if dep else "") + getsource(funcs[pid])


adj = "vertices là list các đỉnh phân biệt cùng kiểu int hoặc str. edges là list các tuple (u, v) của đồ thị đơn vô hướng. Hai đầu khác nhau và thuộc vertices. Không lặp cạnh kể cả đảo chiều. Đồ thị có thể rỗng."
tree = "graph là dict lồng nhau của đồ thị vô hướng đối xứng có 1–10 đỉnh, đủ khóa, không có khuyên. Nhãn cùng kiểu int hoặc str. Trọng số và limit là số nguyên không âm."
walk = "graph là dict các list kề của đơn đồ thị vô hướng, đủ khóa kể cả đỉnh cô lập. Nhãn cùng kiểu int hoặc str. path là list cùng kiểu nhãn, có thể chứa đỉnh lạ. Đồ thị có ít nhất một đỉnh. Dãy rỗng luôn trả về (False, False)."
meta = {
    "B01": (
        "Loại bỏ đỉnh trùng lặp",
        "Trả về list các nhãn phân biệt theo thứ tự xuất hiện đầu tiên. Không sắp xếp lại. Danh sách rỗng trả về [].",
        "vertices là list các số nguyên hoặc chuỗi, có thể chứa nhãn lặp.",
        "O(n)",
        "Duyệt từ trái sang phải.|Lưu các nhãn đã gặp.|dict.fromkeys giữ thứ tự thêm khóa.",
    ),
    "B02": (
        "Các phép toán trên tập hợp",
        "Trả về tuple gồm bốn list theo thứ tự hợp, giao, hiệu A − B và hiệu đối xứng của A và B. Mỗi list tăng dần, không chứa phần tử lặp.",
        "A và B là hai list số nguyên, có thể rỗng và có thể lặp.",
        "O(n log n) với n = len(A) + len(B)",
        "Đưa hai list về set.|Hiệu đối xứng gồm các phần tử thuộc đúng một tập.|Gọi sorted cho từng kết quả.",
    ),
    "B03": (
        "Đếm số lần xuất hiện của mỗi đỉnh",
        "Trả về dict ánh xạ mỗi nhãn tới số lần xuất hiện của nó. Không yêu cầu thứ tự khóa. Dữ liệu rỗng trả về {}.",
        "vertices là list số nguyên hoặc chuỗi, có thể rỗng hoặc lặp nhãn. Tự đếm bằng dict, không dùng Counter.",
        "O(n)",
        "Tạo dict rỗng.|Số đếm ban đầu là 0.|Tăng giá trị bằng get(v, 0) + 1.",
    ),
    "B04": (
        "Sắp xếp cạnh theo trọng số",
        "Trả về list tất cả các cạnh, sắp xếp tăng dần theo trọng số w, rồi đỉnh đầu u, cuối cùng là v. Giữ nguyên thứ tự hai đầu mỗi cạnh và giữ cả cạnh trùng.",
        "edges là list các tuple (u, v, w), có thể rỗng. Nhãn cùng kiểu int hoặc str. Trọng số nguyên có thể âm, dương hoặc bằng 0.",
        "O(m log m)",
        "Ưu tiên trọng số trước nhãn.|Khóa so sánh là bộ ba (w, u, v).|Dùng sorted để tạo list mới.",
    ),
    "B05": (
        "Mô phỏng ngăn xếp và hàng đợi",
        "Bắt đầu với stack và queue rỗng. Mỗi push thêm x vào cả hai. Mỗi pop lấy phần tử mới nhất của stack và cũ nhất của queue, ghi None nếu rỗng. Trả về tuple (stack_result, queue_result) gồm hai list kết quả pop theo thời gian. Không có pop thì trả ([], []).",
        "operations là list các tuple ('push', x) hoặc ('pop',). Dùng list cho stack và collections.deque cho queue.",
        "O(n)",
        "Tách riêng hai cấu trúc và hai list kết quả.|push gọi append trên cả hai.|Kiểm tra rỗng trước pop và popleft.",
    ),
    "B06": (
        "Xây dựng danh sách kề",
        "Từ danh sách cạnh, trả về dict ánh xạ mỗi đỉnh tới list các đỉnh kề theo thứ tự tăng dần. Lưu cả hai chiều và giữ đỉnh cô lập với list rỗng. Đồ thị rỗng trả về {}.",
        adj,
        "O(V + E log V)",
        "Tạo một list cho mỗi đỉnh.|Thêm cả u vào hàng v và v vào hàng u.|Sắp xếp từng hàng.",
    ),
    "B07": (
        "Xây dựng ma trận kề",
        "Trả về list gồm n hàng độc lập, mỗi hàng n số nguyên, với n = len(vertices). Ô [i][j] bằng 1 nếu vertices[i] kề vertices[j], ngược lại bằng 0. Giữ đúng thứ tự vertices. Ma trận đối xứng, đường chéo bằng 0. Nếu không có đỉnh, trả về [].",
        adj,
        "O(V² + E)",
        "Ánh xạ nhãn sang chỉ số bằng enumerate.|Tạo từng hàng riêng biệt.|Đặt cả hai ô đối xứng bằng 1.",
    ),
    "XM1": (
        "Cây khung có giới hạn chi phí từng cạnh",
        "Chỉ được dùng cạnh có trọng số không vượt quá limit. Trả về tổng trọng số nhỏ nhất để nối tất cả các đỉnh. Trả về -1 nếu không thể và 0 nếu chỉ có một đỉnh.",
        tree,
        "O(VE + V)",
        "Giữ cạnh bằng ngưỡng.|Dùng Prim trên các cạnh hợp lệ.|Không tìm được cạnh qua biên khi chưa nối đủ thì trả -1.",
    ),
    "XM2": (
        "Cây khung khi cấm một mức trọng số",
        "Mọi cạnh có trọng số đúng bằng limit đều bị cấm. Trả về tổng trọng số nhỏ nhất của cây khung còn lại. Trả về -1 nếu không thể nối đủ đỉnh và 0 nếu chỉ có một đỉnh.",
        tree,
        "O(VE + V)",
        "Loại cạnh bằng ngưỡng, vẫn giữ cạnh lớn hơn.|Dùng Prim với cạnh được phép.|Phát hiện trường hợp mất liên thông.",
    ),
    "XP1": (
        "Một dãy đỉnh, hai loại đường đi",
        "Trả về tuple hai bool (Euler, Hamilton). Euler đúng nếu path dùng mỗi cạnh đúng một lần, có thể khép kín. Hamilton đúng nếu path qua mỗi đỉnh đúng một lần. Phải kiểm tra các bước kề nhau. Nếu không có cạnh, một đỉnh hợp lệ là đường Euler.",
        walk,
        "O(V + E + len(path))",
        "Kiểm tra nhãn và các cặp kề.|Dùng tập cạnh vô hướng cho Euler.|Đếm số đỉnh phân biệt cho Hamilton.",
    ),
    "XP2": (
        "Nhận diện đồng thời hai loại chu trình",
        "Trả về tuple hai bool (Euler, Hamilton) cho dãy khép kín path. Euler phải dùng mỗi cạnh đúng một lần. Nếu không có cạnh, một đỉnh hợp lệ là chu trình Euler. Hamilton cần ít nhất ba đỉnh, thăm mỗi đỉnh đúng một lần rồi trở về đỉnh đầu. Mọi bước phải có cạnh.",
        walk,
        "O(V + E + len(path))",
        "Kiểm tra điều kiện khép kín.|Đếm cạnh vô hướng và phát hiện lặp.|Bỏ bản sao đỉnh đầu ở cuối khi đếm đỉnh Hamilton.",
    ),
}


notes = {
    "B01": [
        "A và B xuất hiện nhiều lần nhưng chỉ được ghi khi gặp lần đầu.",
        "Nhãn 3 được giữ ở đầu dù lớn hơn 1 và 2.",
        "Không có nhãn nào để giữ.",
    ],
    "B02": [
        "2 và 3 thuộc cả hai tập. Chỉ 1 thuộc riêng A và chỉ 4 thuộc riêng B.",
        "Các lần lặp của 3 và 5 không làm thay đổi kết quả.",
        "Cả bốn phép toán đều cho tập rỗng.",
    ],
    "B03": [
        "Sáu phần tử gồm ba A, hai B và một C.",
        "Nhãn 1, 2, 3 lần lượt xuất hiện một, hai và ba lần.",
        "Không có khóa nào để đếm.",
    ],
    "B04": [
        "Cạnh CD nhẹ nhất. Khi AC và BC hòa, A đứng trước B.",
        "Các trọng số bằng nhau nên so sánh u trước, rồi v.",
        "Không có cạnh để sắp xếp.",
    ],
    "B05": [
        "Lần lấy đầu tiên cho C ở stack và A ở queue. Sau khi thêm D, lần lấy tiếp theo cho D và B.",
        "Hai lần lấy ở đầu và cuối đều gặp cấu trúc rỗng.",
        "Không có thao tác lấy phần tử.",
    ],
    "B06": [
        "D cô lập nên vẫn có khóa với list rỗng.",
        "Các đỉnh kề của 1 được ghi theo thứ tự 2, 4, 5.",
        "Không có đỉnh nên dict rỗng.",
    ],
    "B07": [
        "D cô lập nên hàng cuối và cột cuối đều bằng 0.",
        "Hàng đầu ứng với C, đỉnh chỉ kề A ở cột thứ hai.",
        "Không có đỉnh nên không có hàng nào.",
    ],
    "XM1": [
        "Giữ hai cạnh trọng số 1 và 2, tổng bằng 3.",
        "Cạnh duy nhất vượt ngưỡng.",
        "Không cần cạnh nào để nối một đỉnh.",
    ],
    "XM2": [
        "Bỏ cạnh trọng số 2, còn hai cạnh có tổng bằng 4.",
        "Cạnh duy nhất bị cấm.",
        "Cây một đỉnh có chi phí 0.",
    ],
    "XP1": [
        "Mỗi cạnh được dùng một lần nhưng đỉnh 1 bị lặp.",
        "Dãy đi qua đủ các cạnh và các đỉnh, mỗi phần tử đúng một lần.",
        "Dãy gồm một đỉnh thỏa cả hai điều kiện.",
    ],
    "XP2": [
        "Tam giác khép kín dùng đủ mọi cạnh và qua đủ ba đỉnh.",
        "Hai đầu dãy khác nhau.",
        "Không có cạnh nên chu trình Euler tầm thường hợp lệ. Chu trình Hamilton cần ít nhất ba đỉnh.",
    ],
}


def describe(pid):
    title, desc, rules, cost, hints = meta[pid]
    fn = funcs[pid]
    return dict(
        id=pid,
        title=title,
        description=desc,
        constraints=rules,
        difficulty=(
            "Dễ"
            if pid.startswith("B")
            else "Trung bình" if pid.startswith("XM") else "Khá"
        ),
        group="Lý thuyết đồ thị" if pid.startswith("B") else "Thi tổng hợp",
        function=fn.__name__,
        template=f"def {fn.__name__}{signature(fn)}:\n    pass\n",
        complexity=cost,
        hints=hints.split("|"),
        examples=[
            dict(
                input="\n".join(f"{k} = {v!r}" for k, v in a.items()),
                expected=repr(fn(**a)),
                explanation=notes[pid][i],
            )
            for i, a in enumerate(examples[pid])
        ],
    )


problems = {p: describe(p) for p in funcs}
