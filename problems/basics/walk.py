from collections import deque
from .solvers import funcs, sort_edges


def graph_for(pid, a, *, include_edges=True):
    if "graph" in a:
        return a["graph"]
    if pid == "B02":
        nodes = a["A"] + a["B"]
    elif pid == "B04":
        nodes = [v for e in a["edges"] for v in e[:2]]
    elif pid == "B05":
        nodes = list(range(1, len(a["operations"]) + 1))
    else:
        nodes = a["vertices"]
    g = {v: {} for v in nodes}
    if pid == "B04" and include_edges:
        for u, v, w in a["edges"]:
            g[u][v] = w
    if pid in ("B06", "B07"):
        for u, v in a["edges"]:
            g[u][v] = g[v][u] = None
    return g


def walk(pid, a, frame):
    g = graph_for(pid, a, include_edges=False)
    if (
        len(g) > 80
        or sum(map(len, g.values())) > 600
        or any(len(v) > 600 for v in a.values() if type(v) == list)
    ):
        raise ValueError("Hãy chọn dữ liệu nhỏ hơn để quan sát từng bước.")

    def show(text, *args, **opts):
        frame(text, *args, graph=g, **opts)

    show("Đọc dữ liệu đầu vào.")
    if pid in ("B01", "B03"):
        counts = {}
        for v in a["vertices"]:
            counts[v] = counts.get(v, 0) + 1
            show(
                f"Gặp {v!r} lần {counts[v]}. Thứ tự nhãn phân biệt là {list(counts)}.",
                counts,
                values=counts,
                caption="Số lần gặp",
            )
    elif pid == "B02":
        for name, row in zip(
            ["Hợp", "Giao", "Hiệu A − B", "Hiệu đối xứng"], funcs[pid](**a)
        ):
            show(f"{name} sau khi sắp xếp là {row}.", row)
    elif pid == "B04":
        for i, (u, v, w) in enumerate(sort_edges(a["edges"]), 1):
            g[u][v] = w
            show(
                f"Vị trí {i} nhận cạnh {(u,v,w)} với khóa {(w,u,v)}.",
                [u, v],
                active=(u, v),
            )
    elif pid == "B05":
        stack = []
        queue = deque()
        for i, op in enumerate(a["operations"], 1):
            if op[0] == "push":
                stack.append(op[1])
                queue.append(op[1])
                action = f"Thêm {op[1]!r} vào cả hai."
            else:
                x = stack.pop() if stack else None
                y = queue.popleft() if queue else None
                action = f"Stack lấy {x!r}, queue lấy {y!r}."
            show(f"Thao tác {i}. {action} Stack = {stack}, queue = {list(queue)}.", [i])
    elif pid in ("B06", "B07"):
        adj = {u: [] for u in g}
        index = {u: i for i, u in enumerate(g)}
        matrix = [[0] * len(g) for _ in g]
        chosen = []
        for u, v in a["edges"]:
            adj[u].append(v)
            adj[v].append(u)
            i, j = index[u], index[v]
            matrix[i][j] = matrix[j][i] = 1
            chosen.append((u, v))
            show(
                f"Ghi cả hai chiều của cạnh {u} – {v}. Thứ tự đỉnh là {list(g)}.",
                [u, v],
                chosen,
                active=(u, v),
                values=adj if pid == "B06" else None,
                caption="Danh sách kề",
                matrix=matrix if pid == "B07" else None,
            )
        show(
            "Giữ cả những đỉnh cô lập.",
            g,
            chosen,
            values={u: sorted(v) for u, v in adj.items()} if pid == "B06" else None,
            caption="Danh sách kề đã sắp xếp",
            matrix=matrix if pid == "B07" else None,
        )
    elif pid.startswith("XM"):
        seen = {next(iter(g))}
        show("Bắt đầu từ một đỉnh. Cây một đỉnh có chi phí 0.", seen)
        chosen = []
        while len(seen) < len(g):
            edge = min(
                (
                    (w, v, u)
                    for u in seen
                    for v, w in g[u].items()
                    if v not in seen
                    and (w <= a["limit"] if pid == "XM1" else w != a["limit"])
                ),
                default=None,
            )
            if edge is None:
                show("Không còn cạnh hợp lệ để nối phần còn lại.", seen, chosen)
                break
            w, v, u = edge
            seen.add(v)
            chosen.append((u, v))
            show(f"Chọn cạnh {u} – {v} có trọng số {w}.", seen, chosen, active=(u, v))
    else:
        path = a["path"]
        used = []
        for u, v in zip(path, path[1:]):
            if u not in g or v not in g[u]:
                show(f"Thiếu cạnh {u} – {v}.")
                break
            used.append((u, v))
            show(
                f"Đã đi {len(used)} bước qua {len(set(path[:len(used)+1]))} đỉnh phân biệt.",
                path[: len(used) + 1],
                used,
                active=(u, v),
            )
        show("Đối chiếu số cạnh đã dùng và số đỉnh phân biệt.", path, used)
    if not g:
        show("Đầu vào rỗng. Áp dụng quy ước của đề.")
    return repr(funcs[pid](**a))
