from random import Random
from .solvers import build_residual_graph, kruskal

ab = (0, 1, 2)
bc = (1, 2, 1)
ac = (0, 2, 7)
tri = [ab, bc, ac]
tie = [ab, (1, 2, 2), (0, 2, 2)]
neg = [(0, 1, -3), (1, 2, 0), (0, 2, 4)]
rev = [(1, 0, 2), bc]
# The proposed edge set may be invalid, even though the graph is always valid.
trees = [
    ("Cây nhẹ nhất", 3, tri, [ab, bc]),
    ("Cây khung nặng hơn", 3, tri, [ab, ac]),
    ("Cạnh đảo chiều", 3, tri, rev),
    ("Một đỉnh", 1, [], []),
    ("Ứng viên rỗng", 3, tri, []),
    ("Cạnh không tồn tại", 3, [ab, bc], [ab, ac]),
    ("Đỉnh lạ", 3, tri, [ab, (1, 3, 1)]),
    ("Sai trọng số", 3, tri, [ab, (1, 2, 0)]),
    ("Khuyên", 3, tri, [ab, (2, 2, 1)]),
    ("Trùng cạnh", 3, tie, [ab, ab]),
    ("Lặp cạnh ngược", 3, tie, [ab, (1, 0, 2)]),
    ("Đủ số cạnh nhưng có chu trình", 4, tri + [(2, 3, 7)], tri),
    ("Cây không tối ưu", 3, tri, [bc, ac]),
    ("Trọng số âm và 0", 3, neg, neg[:2]),
    ("Đồ thị rời", 4, [ab, (2, 3, 3)], [ab, bc, (2, 3, 3)]),
    ("MST thứ nhất", 3, tie, tie[:2]),
    ("MST khác cùng trọng số", 3, tie, tie[1:]),
    ("Tổng bằng MST nhưng sai cạnh", 3, tri, [(0, 1, 1), (1, 2, 2)]),
    ("Cạnh duy nhất", 2, [ab], [ab]),
    ("Cây ban đầu", 4, tri[:2] + [(2, 3, 0)], rev + [(2, 3, 0)]),
    ("Thừa một cạnh", 3, tri, tri),
    ("Đảo thứ tự", 3, tri, [bc, ab]),
    ("Cây toàn cạnh âm", 3, [(0, 1, -8), (0, 2, -2)], [(0, 1, -8), (0, 2, -2)]),
    ("Mọi trọng số bằng 0", 3, [(0, 1, 0), (0, 2, 0)], [(0, 1, 0), (0, 2, 0)]),
]
removals = [
    ("Xóa cạnh thuộc MST", 3, tri, ab),
    ("Xóa cạnh ngoài MST", 3, tri, ac),
    ("Xóa cạnh duy nhất", 2, [ab], ab),
    ("Có MST thay thế", 3, tie, ab),
    ("Tách hai cụm", 6, tri + [(3, 4, 2), (4, 5, 0), (2, 3, -1)], (2, 3, -1)),
    ("Cây ban đầu", 3, tri[:2], bc),
    ("Ban đầu không liên thông", 4, tri, ab),
    ("Xóa trọng số âm", 3, neg, neg[0]),
    ("Xóa trọng số 0", 3, neg, neg[1]),
    ("Xóa chiều ngược", 3, tri, (1, 0, 2)),
    ("Giữ cạnh âm", 3, neg, neg[2]),
    ("Đỉnh cô lập", 4, tri + [(2, 3, 1)], (2, 3, 1)),
]
network = [ab, (0, 2, 1), (1, 2, 4), (2, 1, 3)]
flow = [
    ("Hai chiều khác sức chứa", 3, network, [0]),
    ("Chỉ có chiều ngược", 2, [(1, 0, 7)], [0]),
    ("Đường duy nhất", 3, [ab, bc], [0, 1]),
    ("Cạnh nội bộ", 4, [ab, (2, 3, 1)], [0, 1]),
    ("Không có cạnh", 4, [], [0, 2]),
    ("Sức chứa bằng 0", 3, [(0, 1, 0), (1, 2, 0)], [0]),
    ("Chu trình dương", 3, tri + [(2, 0, 1)], [0, 1]),
    ("Cạnh ngược dương", 3, [(0, 1, 0), (1, 0, 3), bc], [0]),
    ("Nhiều đường tăng", 4, [ab, (1, 3, 2), (0, 2, 5), (2, 3, 1)], [0, 1]),
    ("Nhiều lát cắt tối ưu", 3, [ab, (1, 2, 2)], [0]),
    ("Đỉnh cô lập", 4, [(0, 3, 4)], [0, 1, 2]),
    (
        "Dùng cạnh dư ngược",
        6,
        [(0, 1, 1), (0, 2, 1), (1, 3, 1), (1, 4, 1), (2, 3, 1), (3, 5, 1), (4, 5, 1)],
        [0, 1, 2],
    ),
    ("Sức chứa rất lớn", 2, [(0, 1, 10**12)], [0]),
    ("Đích cô lập", 3, [ab], [0, 1]),
    ("Cả hai hướng qua lát cắt", 3, [ab, (1, 0, 9), bc, (2, 1, 8)], [0, 2]),
    ("Duyệt nhiều bước", 5, [ab, bc, (2, 3, 9), (3, 4, 5)], [0, 1, 2, 3]),
]


def fixed(pid, i):
    if pid == "MF01":
        rows = (
            [
                ("Bị chặn bởi cạnh 0", 3, [ab, (1, 2, 0)], [0]),
                ("Một đỉnh", 1, [], [0]),
                ("Đi qua nhiều cạnh", 3, [ab, bc], [0]),
            ]
            + flow[:2]
            + flow[3:]
        )
    elif pid.startswith("MF"):
        rows = flow
    elif pid == "MST03":
        rows = removals
    else:
        rows = trees
    if i >= len(rows):
        return None
    title, n, edges, spec = rows[i]
    nodes = "ABCDEFGHIJK"
    g = {v: {} for v in nodes[:n]}
    for u, v, w in edges:
        g[nodes[u]][nodes[v]] = w
        if pid.startswith("MST"):
            g[nodes[v]][nodes[u]] = w
    if pid == "MF01":
        a = dict(residual=build_residual_graph(g), source="A")
    elif pid == "MF02":
        a = dict(graph=g, S={nodes[x] for x in spec})
    elif pid == "MF03":
        a = dict(graph=g, source="A", sink=nodes[n - 1])
    elif pid == "MST03":
        a = dict(graph=g, u=nodes[spec[0]], v=nodes[spec[1]])
    else:
        a = dict(graph=g, edges=[(nodes[u], nodes[v], w) for u, v, w in spec])
    return title, a


def network_graph(nodes, r, density, low, high, directed, connected):
    g = {x: {} for x in nodes}

    def put(u, v):
        g[u][v] = r.randint(low, high)
        if not directed:
            g[v][u] = g[u][v]

    active = nodes if connected else nodes[:-1]
    for i, u in enumerate(active):
        for v in active if directed else active[:i]:
            if u != v and r.random() < density:
                put(u, v)
        if connected and i:
            put(r.choice(active[:i]), u)
    return g


def valid_tree(g, r):
    _, es = kruskal(g)
    r.shuffle(es)
    return [(v, u, w) if r.randrange(2) else (u, v, w) for u, v, w in es]


def invalid_tree(es, r):
    if not es:
        return []
    u, v, w = es[0]
    return r.choice(
        [
            es[1:],
            es + [(v, u, w)],
            [(u, v, w + 1)] + es[1:],
            [(u, u, w)] + es[1:],
            [(v, u, w)] + es[:-1] if len(es) > 1 else es + es,
        ]
    )


def generate(
    pid,
    seed,
    n=None,
    density=None,
    low=None,
    high=None,
    directed=None,
    connected=None,
    strings=None,
):
    r = Random(seed)
    mst = pid.startswith("MST")
    n = r.randint(3, 10) if n is None else n
    minimum = 2 if pid in ("MST03", "MF02", "MF03") else 1
    if not minimum <= n <= 10:
        raise ValueError(f"Số đỉnh phải từ {minimum} đến 10.")
    if directed and mst:
        raise ValueError("Cần đồ thị vô hướng.")
    directed = not mst if directed is None else directed
    connected = (
        (pid in ("MST01", "MST02", "MST03") or seed % 5 != 0)
        if connected is None
        else connected
    )
    if pid == "MST03" and n == 2 and not connected:
        raise ValueError("Cần một cạnh để xóa.")
    low = (-7 if mst else 0) if low is None else low
    high = 14 if high is None else high
    density = r.uniform(0.12, 0.95) if density is None else density
    if not 0 <= density <= 1 or low > high or not mst and low < 0:
        raise ValueError("Miền trọng số hoặc mật độ không hợp lệ.")
    nodes = r.sample(
        (
            list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
            if (seed % 2 if strings is None else strings)
            else range(-23, 90)
        ),
        n,
    )
    g = network_graph(nodes, r, density, low, high, directed, connected)
    if pid == "MF01":
        return dict(residual=build_residual_graph(g), source=nodes[0])
    if pid == "MF02":
        return dict(graph=g, S=set(r.sample(nodes, r.randint(1, n - 1))))
    if pid == "MF03":
        return dict(graph=g, source=nodes[0], sink=nodes[-1])
    if pid == "MST03":
        choices = [(u, v) for u in g for v in g[u]]
        if not choices:
            u, v = nodes[:2]
            g[u][v] = g[v][u] = r.randint(low, high)
        else:
            u, v = r.choice(choices)
        return dict(graph=g, u=u, v=v)
    es = valid_tree(g, r)
    if seed % 4 in (0, 1):
        es = invalid_tree(es, r)
    return dict(graph=g, edges=es)


def cases(pid):
    suite = []
    seen = set()
    for i, group in enumerate(
        ["Sample"] * 3
        + ["Basic"] * 12
        + ["Edge Cases"] * 20
        + ["Hidden"] * 20
        + ["Random"] * 25
        + ["Regression"] * 10
        + ["Stress"] * 10
    ):
        seed = (
            list(("MST01", "MST02", "MST03", "MF01", "MF02", "MF03")).index(pid) + 20
        ) * 10000 + i
        item = fixed(pid, i if i < 3 else i - 12) if i < 3 or 15 <= i < 35 else None
        if item:
            title, a = item
        else:
            opts = (
                {"n": 10, "density": 1.0, "connected": True}
                if group == "Stress"
                else {}
            )
            if group == "Regression":
                opts.update(low=0, high=1, density=0.8)
            if group == "Basic":
                opts.update(n=3 + i % 3)
            if group == "Edge Cases":
                opts.update(n=6 + i % 5, density=0.05 if i % 2 else 0.95)
            while True:
                a = generate(pid, seed, **opts)
                if repr(a) not in seen:
                    break
                seed += 1001
            g = next(iter(a.values()))
            title = f"{len(g)} đỉnh, {sum(map(len,g.values()))//(2 if pid.startswith('MST') else 1)} cạnh"
            if group == "Regression":
                title += " · trọng số 0 và 1"
        seen.add(repr(a))
        purpose = {
            "MST01": "Kiểm tra cạnh, trọng số và tính liên thông.",
            "MST02": "Phân biệt cây khung hợp lệ với cây tối ưu.",
            "MST03": "Xóa cả hai chiều rồi kiểm tra khả năng kết nối.",
            "MF01": "Chỉ duyệt các cạnh có sức chứa dư dương.",
            "MF02": "Chỉ cộng các cạnh từ S sang T.",
            "MF03": "Đối chiếu với mọi phân hoạch tách nguồn và đích.",
        }[pid]
        suite.append(
            dict(
                id=f"{pid}-{i+1:03}",
                group=group,
                name=title,
                purpose=title + ". " + purpose,
                args=a,
                seed=seed,
            )
        )
    return suite
