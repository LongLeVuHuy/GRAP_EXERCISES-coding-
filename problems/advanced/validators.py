from itertools import combinations
from inspect import signature
from .solvers import funcs, prim, kruskal


def check(pid, args):
    def require(cond, msg):
        if not cond:
            raise ValueError(msg)

    require(
        set(args) == set(signature(funcs[pid]).parameters),
        "Tên tham số phải khớp với mẫu hàm.",
    )
    g = args["residual" if pid == "MF01" else "graph"]
    minimum = 2 if pid in ("MF03", "MF02", "MST03") else 1
    require(
        type(g) == dict and minimum <= len(g) <= 10,
        f"Cần dictionary gồm {minimum}–10 đỉnh.",
    )
    label = type(next(iter(g)))
    require(
        label in (int, str)
        and all(type(k) == label and type(v) == dict for k, v in g.items()),
        "Nhãn phải cùng kiểu int hoặc str và mỗi đỉnh phải có dictionary kề.",
    )

    def vertex(x):
        return type(x) == label and x in g

    for u, row in g.items():
        for v, w in row.items():
            require(
                vertex(v) and v != u and type(w) == int,
                "Kiểm tra nhãn đỉnh, khuyên và trọng số nguyên.",
            )
            if pid.startswith("MST"):
                require(g[v].get(u) == w, "Hai chiều phải có cùng trọng số.")
            else:
                require(w >= 0, "Sức chứa không âm.")
                if pid == "MF01":
                    require(u in g[v], "Đồ thị dư phải có cạnh ngược.")
    for k in ("u", "v", "source", "sink"):
        if k in args:
            require(vertex(args[k]), f"{k} phải thuộc đồ thị.")
    if pid == "MST03":
        require(args["v"] in g[args["u"]], "Cạnh cần xóa phải tồn tại.")
    if pid == "MF03":
        require(args["source"] != args["sink"], "Nguồn và đích phải khác nhau.")
    if pid == "MF02":
        require(
            type(args["S"]) == set
            and 0 < len(args["S"]) < len(g)
            and all(map(vertex, args["S"])),
            "S phải là tập con thực sự, khác rỗng.",
        )
    if "edges" in args:
        require(
            type(args["edges"]) == list
            and all(
                type(e) == tuple
                and len(e) == 3
                and type(e[0]) in (int, str)
                and type(e[1]) in (int, str)
                and type(e[2]) == int
                for e in args["edges"]
            ),
            "edges phải là list các tuple (u, v, trọng số nguyên).",
        )


def tree_error(graph, edges, optimal):
    if len(edges) != len(graph) - 1:
        return f"Cần {len(graph)-1} cạnh nhưng danh sách có {len(edges)} cạnh."
    groups = {k: {k} for k in graph}
    used = set()
    cycle = False
    for u, v, w in edges:
        if u not in graph or v not in graph:
            return f"Cạnh {u!r}–{v!r} có đầu mút ngoài đồ thị."
        if u == v:
            return f"Cạnh {u!r}–{v!r} là khuyên."
        if v not in graph[u]:
            return f"Không có cạnh {u!r}–{v!r} trong đồ thị."
        if graph[u][v] != w:
            return f"Cạnh {u!r}–{v!r} có trọng số {graph[u][v]}, khác {w}."
        key = frozenset([u, v])
        if key in used:
            return f"Cạnh {u!r}–{v!r} bị dùng hai lần. Đổi chiều vẫn là cùng một cạnh vô hướng."
        used.add(key)
        if groups[u] == groups[v]:
            cycle = True
        merged = groups[u] | groups[v]
        for x in merged:
            groups[x] = merged
    if cycle:
        return "Có chu trình và các đỉnh chưa nối hết với nhau dù đã có đủ n − 1 cạnh."
    if optimal:
        cost = sum(w for _, _, w in edges)
        best = prim(graph, next(iter(graph)))[0]
        if cost != best:
            return (
                f"Cây hợp lệ nhưng có tổng trọng số {cost}, lớn hơn mức tối ưu {best}."
            )
    return ""


def capacity(graph, S):
    return sum(graph[u].get(v, 0) for u in S for v in graph.keys() - S)


def oracle_cut(graph, source, sink):
    others = set(graph) - {source, sink}
    return min(
        capacity(graph, set(part) | {source})
        for k in range(len(others) + 1)
        for part in combinations(others, k)
    )


def validate(pid, args, actual):
    g = args.get("graph", args.get("residual"))
    label = type(next(iter(g)))
    if pid in ("MST01", "MST02"):
        if type(actual) != bool:
            return "IT", "Cần trả về bool (True hoặc False), không dùng số 0 hay 1."
        error = tree_error(g, args["edges"], pid == "MST02")
        if actual == bool(error):
            return "WA", error or (
                "Các cạnh tạo thành cây khung tối ưu. Chỉ cần bằng tổng trọng số, không cần trùng danh sách cạnh."
                if pid == "MST02"
                else "Đủ n − 1 cạnh hợp lệ và tất cả đỉnh liên thông. Bài này không yêu cầu tối ưu."
            )
    elif pid == "MST03":
        if type(actual) != int and not (
            type(actual) == float and actual == float("inf")
        ):
            return "IT", 'Cần trả về tổng trọng số nguyên hoặc float("inf").'
        u, v = args["u"], args["v"]
        h = {
            x: {y: w for y, w in row.items() if {x, y} != {u, v}}
            for x, row in g.items()
        }
        best = kruskal(h)[0]
        if best != actual:
            why = (
                'đồ thị không liên thông nên phải trả về float("inf").'
                if best == float("inf")
                else f"tổng trọng số MST mới là {best}."
            )
            return "WA", f"Sau khi xóa cả hai chiều của cạnh {u!r}–{v!r}, " + why
    elif pid == "MF01":
        if type(actual) != set or not all(type(v) == label for v in actual):
            return "IT", "Trả về set các nhãn đỉnh cùng kiểu với nguồn."
        reach = {args["source"]}
        for _ in g:
            reach |= {v for u in reach for v, w in g[u].items() if w > 0}
        if actual != reach:
            return (
                "WA",
                f"Chỉ đi theo cạnh có sức chứa dư dương, kể cả nguồn. Thiếu {sorted(reach-actual)}, không đến được {sorted(actual-reach)}.",
            )
    elif pid == "MF02":
        if type(actual) != int:
            return "IT", "Sức chứa phải là số nguyên."
        S = args["S"]
        best = capacity(g, S)
        if actual != best:
            return (
                "WA",
                f"Tổng từ S sang T là {best}. Tổng chiều ngược là {capacity(g,g.keys()-S)} và không được cộng vào.",
            )
    elif pid == "MF03":
        if type(actual) != tuple or len(actual) != 3:
            return "IT", "Trả về tuple (S, T, capacity)."
        S, T, c = actual
        if (
            type(S) != set
            or type(T) != set
            or type(c) != int
            or not all(type(v) == label for v in S | T)
        ):
            return (
                "IT",
                "S và T phải là set chứa nhãn đúng kiểu. Sức chứa là số nguyên.",
            )
        if S & T:
            return "WA", f"Hai tập có đỉnh chung {sorted(S&T)}."
        if S | T != set(g):
            return (
                "WA",
                f"Phân hoạch thiếu {sorted(g.keys()-(S|T))} và thừa {sorted((S|T)-g.keys())}.",
            )
        if args["source"] not in S or args["sink"] not in T:
            return "WA", "Nguồn phải thuộc S và đích phải thuộc T."
        cost = capacity(g, S)
        if cost != c:
            return (
                "WA",
                f"Với phân hoạch này, sức chứa từ S sang T trên mạng gốc là {cost}, khác {c}. Hãy kiểm tra xem bạn có dùng nhầm mạng dư hay không.",
            )
        best = oracle_cut(**args)
        if cost != best:
            return (
                "WA",
                f"Lát cắt hợp lệ nhưng sức chứa {cost} lớn hơn giá trị tối ưu {best}.",
            )
    return "AC", ""
