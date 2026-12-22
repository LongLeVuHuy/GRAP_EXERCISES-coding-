from random import Random
from .reference import find_euler_path
from .validator import check


def graph_of(vs, edges):
    g = {v: [] for v in vs}
    for u, v in edges:
        if v not in g[u]:
            g[u].append(v)
            g[v].append(u)
    return g


def line(vs):
    return list(zip(vs, vs[1:]))


def ring(vs):
    return line(vs + [vs[0]])


def clique(vs):
    return [(a, b) for i, a in enumerate(vs) for b in vs[i + 1 :]]


def undirected(vs, r, density, connected, max_edges):
    active = vs if connected else vs[:-1]
    edges = line(active)
    candidates = clique(active)
    r.shuffle(candidates)
    for e in candidates:
        if e not in edges and len(edges) < max_edges and r.random() < density:
            edges.append(e)
    return graph_of(vs, edges)


def hamiltonian(vs, r, density):
    edges = ring(vs)
    edges.extend(e for e in clique(vs) if r.random() < density)
    return graph_of(vs, edges)


def non_hamiltonian(vs, r, density):
    return graph_of(vs, line(vs) + [e for e in clique(vs[:-1]) if r.random() < density])


def euler_walk(vs, r, circuit):
    route = vs + [vs[0]] if circuit else vs[:]
    if len(vs) >= 5 and r.choice([False, True]):
        route = vs[:3] + [vs[0]] + vs[3:] + ([vs[0]] if circuit else [])
    return graph_of(vs, line(route)), route


def break_walk(path, mode):
    if mode == 0:
        return path[:-1]
    if mode == 1:
        return path[:2] + path[:1] + path[1:]
    if mode == 2:
        return path[:1] + ["?"] + path[2:]
    return path + path[1:]


def generate(pid, seed, **options):
    r = Random(seed)
    mx = {"EH04": 8, "EH05": 7}.get(pid, 10)
    n = options.get("n", r.randint(4, mx))
    den = options.get("density", r.uniform(0.1, 0.9))
    if not (1 <= n <= mx and 0 <= den <= 1):
        raise ValueError(f"Chọn từ 1 đến {mx} đỉnh và mật độ trong [0, 1].")
    if options.get("directed"):
        raise ValueError("Chọn đồ thị vô hướng.")
    vs = r.sample(
        (
            list("QWERTYUIOPASDFGHJKL")
            if options.get("strings", r.choice([True, False]))
            else range(-25, 80)
        ),
        n,
    )
    s = vs[0]
    if "n" in options or "connected" in options or "density" in options:
        g = undirected(
            vs, r, den, options.get("connected", True), 12 if pid == "EH04" else 45
        )
        if pid == "EH01":
            path = find_euler_path(g, s)
        else:
            path = vs + ([s] if pid == "EH03" else [])
    elif pid in ("EH01", "EH04"):
        g, path = euler_walk(vs, r, pid == "EH01" or r.choice([True, False]))
        if seed % 2:
            if pid == "EH01":
                path = break_walk(path, seed // 2 % 4)
            else:
                # Three or more leaves give at least four odd vertices.
                links = [(s, v) for v in vs[1:]]
                if n >= 6 and r.random() < 0.7:
                    links.extend(ring(vs[1:4]))
                g = graph_of(vs, links)
    else:
        g = hamiltonian(vs, r, den)
        path = vs + ([s] if pid == "EH03" else [])
        if seed % 2:
            if pid == "EH05":
                g = non_hamiltonian(vs, r, den)
            elif seed % 4 == 1:
                path = break_walk(path, seed // 4 % 4)
            else:
                g = non_hamiltonian(vs, r, den)
                if pid == "EH02":
                    path[-2:] = path[-2:][::-1]
    g = {v: g[v] for v in r.sample(vs, n)}
    for neighbors in g.values():
        r.shuffle(neighbors)
    return dict(graph=g, path=path) if pid <= "EH03" else dict(graph=g, start=s)


def scenarios(pid):
    tests = []

    def add(name, n, edges, path=None, start=0):
        args = dict(graph=graph_of(list(range(n)), edges))
        if pid <= "EH03":
            args["path"] = path
        else:
            args["start"] = start
        tests.append((name, args))

    triangle = ring([0, 1, 2])
    square = ring([0, 1, 2, 3])
    bow = triangle + ring([2, 3, 4])
    if pid == "EH01":
        tests.append(
            (
                "Hai tam giác chung đỉnh",
                dict(
                    graph={
                        "A": ["B", "C"],
                        "B": ["A", "C"],
                        "C": ["B", "A", "D", "E"],
                        "D": ["C", "E"],
                        "E": ["D", "C"],
                    },
                    path=list("ABCDECA"),
                ),
            )
        )
    elif pid == "EH04":
        tests.append(
            (
                "Bắt đầu ở đỉnh bậc lẻ",
                dict(
                    graph=graph_of(
                        list("ABCD"), line(list("ABCAD"))[:-1] + [("C", "D")]
                    ),
                    start="C",
                ),
            )
        )
    else:
        a = dict(graph=graph_of(list("ABCD"), line(list("ABCDA"))))
        a["graph"]["D"].reverse()
        if pid == "EH05":
            a["start"] = "A"
        else:
            a["path"] = list("ABCD" if pid == "EH02" else "ABCDA")
        tests.append(("Đồ thị hình vuông", a))
    if pid == "EH01":
        add("Cạnh bị lặp theo chiều ngược", 2, [(0, 1)], [0, 1, 0])
        add("Chu trình tầm thường", 1, [], [0])
        add("Dãy rỗng", 1, [], [])
        add("Nhiều đỉnh cô lập", 5, [], [4])
        add("Đỉnh lạ", 3, triangle, [0, 1, 9, 0])
        add("Cạnh không tồn tại", 4, square, [0, 2, 1, 3, 0])
        add("Chưa khép kín", 3, [(0, 1), (1, 2)], [0, 1, 2])
        add("Dùng lại cùng chiều", 3, triangle, [0, 1, 2, 0, 1, 2, 0])
        add("Bỏ sót tam giác thứ hai", 5, bow, [0, 1, 2, 0])
        add("Hai thành phần chứa cạnh", 6, triangle + ring([3, 4, 5]), [0, 1, 2, 0])
        add("Đỉnh cô lập ngoài chu trình", 6, bow, [2, 1, 0, 2, 4, 3, 2])
        add("Lặp đỉnh giữa", 5, bow, [0, 2, 3, 4, 2, 1, 0])
        add("Lặp cạnh nhưng độ dài đúng", 4, square, [0, 1, 0, 3, 0])
    elif pid in ("EH02", "EH03"):
        cyc = pid == "EH03"

        def route(p):
            return p + [p[0]] if cyc else p

        add(
            "Thiếu cạnh cuối",
            4,
            [(0, 1), (1, 2)] if not cyc else line([0, 1, 2, 3]),
            route([0, 1, 2, 3]),
        )
        add("Tam giác", 3, triangle, route([0, 1, 2]))
        add("Một đỉnh", 1, [], route([0]))
        add("Hai đỉnh có cạnh nối", 2, [(0, 1)], route([0, 1]))
        add("Hai đỉnh rời nhau", 2, [], route([0, 1]))
        add("Dãy rỗng", 3, triangle, [])
        add("Thiếu đỉnh", 4, clique(list(range(4))), route([0, 1, 2]))
        add("Thừa đỉnh", 4, square, [0, 1, 2, 3, 0] + ([1] if cyc else []))
        add("Lặp đỉnh giữa", 4, clique(list(range(4))), route([0, 1, 2, 1]))
        add("Đỉnh lạ", 3, triangle, route([0, 4, 2]))
        add("Bước nhảy không hợp lệ", 4, square, route([0, 2, 3, 1]))
        add("Đồ thị đầy đủ", 6, clique(list(range(6))), route([4, 1, 2, 0, 5, 3]))
        add("Đường đi chưa khép kín", 4, square, [0, 1, 2, 3])
        add("Hai thành phần", 6, triangle + ring([3, 4, 5]), route(list(range(6))))
        add("Chu trình theo chiều ngược", 4, square, route([0, 3, 2, 1]))
    elif pid == "EH04":
        add("Xuất phát sai đầu", 3, line([0, 1, 2]), start=1)
        add("Không có cạnh", 3, [], start=2)
        add("Đỉnh xuất phát cô lập", 4, triangle, start=3)
        add("Chu trình và đỉnh cô lập", 4, triangle)
        add("Bốn đỉnh bậc lẻ", 4, clique(list(range(4))))
        add("Hai tam giác rời", 6, triangle + ring([3, 4, 5]))
        add("Ghép chu trình con", 5, bow)
        add("Hai đỉnh bậc lẻ", 6, line(list(range(6))))
        add("Tám đỉnh, mười hai cạnh", 8, ring(list(range(8))) + ring([0, 2, 4, 6]))
        add("Một đỉnh", 1, [])
    else:
        add("Hình sao", 4, [(0, 1), (0, 2), (0, 3)])
        add("Tam giác", 3, triangle)
        add("Một đỉnh", 1, [])
        add("Hai đỉnh", 2, [(0, 1)])
        add("Đồ thị đầy đủ", 7, clique(list(range(7))), start=5)
        add("Đường thẳng", 6, line(list(range(6))))
        add("Hai thành phần", 6, triangle + ring([3, 4, 5]))
        add(
            "Cần quay lui",
            7,
            [(0, 3), (0, 4), (0, 2), (1, 3), (1, 4)] + ring(list(range(7))),
        )
        add("Hai chu trình chung đỉnh", 5, bow)
    return tests


def cases(pid):
    fixed = scenarios(pid)
    groups = (
        ["Sample"] * 3
        + ["Basic"] * 12
        + ["Edge Cases"] * 20
        + ["Hidden"] * 20
        + ["Random"] * 25
        + ["Regression"] * 10
        + ["Stress"] * 10
    )
    result = []
    seen = set()
    for i, group in enumerate(groups):
        seed = int(pid[-1]) * 100000 + i
        j = i if i < 3 else i - 12 if 15 <= i < 35 else 100
        if j < len(fixed):
            name, args = fixed[j]
        else:
            while True:
                if group == "Stress":
                    r = Random(seed)
                    n = {"EH04": 8, "EH05": 7}.get(pid, 10)
                    vs = r.sample(range(2, 99), n)
                    if pid == "EH04":
                        r.shuffle(vs)
                        extra = (
                            ring(r.sample(vs[::2], 4))
                            if i % 2 == 0
                            else r.sample(
                                [
                                    e
                                    for e in clique(vs)
                                    if e not in line(vs) and e != (vs[0], vs[-1])
                                ],
                                4,
                            )
                        )
                        args = dict(graph=graph_of(vs, ring(vs) + extra), start=vs[0])
                    elif pid == "EH05":
                        args = dict(
                            graph=(
                                hamiltonian(vs, r, 0.75)
                                if i % 2 == 0
                                else non_hamiltonian(vs, r, r.uniform(0.65, 1))
                            ),
                            start=vs[0],
                        )
                    elif pid == "EH01":
                        g = graph_of(
                            vs,
                            [
                                e
                                for e in clique(vs)
                                if abs(vs.index(e[0]) - vs.index(e[1])) != 5
                            ],
                        )
                        path = find_euler_path(g, vs[0])
                        args = dict(
                            graph=g,
                            path=path if i % 2 == 0 else break_walk(path, i // 2 % 4),
                        )
                    else:
                        args = dict(
                            graph=hamiltonian(vs, r, r.uniform(0.6, 1)),
                            path=(vs if i % 2 == 0 else vs[:-1] + vs[1:2])
                            + ([vs[0]] if pid == "EH03" else []),
                        )
                else:
                    args = generate(pid, seed)
                if group == "Stress":
                    graph = args["graph"]
                    args["graph"] = {
                        u: r.sample(graph[u], len(graph[u])) for u in r.sample(vs, n)
                    }
                if repr(args) not in seen:
                    break
                seed += 100
            g = args["graph"]
            name = f"{len(g)} đỉnh, {sum(map(len,g.values()))//2} cạnh"
            if group == "Regression":
                name += (
                    " · "
                    + {
                        "EH01": "cạnh vô hướng",
                        "EH02": "số lần xuất hiện",
                        "EH03": "cạnh quay về",
                        "EH04": "bậc và liên thông",
                        "EH05": "quay lui",
                    }[pid]
                )
        seen.add(repr(args))
        check(pid, args)
        result.append(
            dict(
                id=f"{pid}-{i+1:03}",
                group=group,
                name=name,
                args=args,
                seed=seed,
                purpose=name
                + ". "
                + {
                    "EH01": "Kiểm tra mỗi cạnh theo cả hai chiều.",
                    "EH02": "Đối chiếu tập đỉnh và các bước liên tiếp.",
                    "EH03": "Xét cả cạnh khép chu trình.",
                    "EH04": "Kiểm tra đỉnh đầu và số cạnh được dùng.",
                    "EH05": "Kiểm tra việc quay lại điểm xuất phát sau khi đi đủ các đỉnh.",
                }[pid],
            )
        )
    return result
