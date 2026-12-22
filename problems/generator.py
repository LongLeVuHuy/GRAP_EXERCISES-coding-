from random import Random
from .reference import build_residual_graph, find_bottleneck, distances

# Edge indices i=10..24. Endpoints are 0 and n-1.
special = [
    (1, [], "Một đỉnh"),
    (4, [(1, 2, 2), (2, 3, 1)], "Nguồn cô lập"),
    (3, [(0, 1, 2)], "Đích cô lập"),
    (4, [(3, 2, 4), (2, 1, 3), (1, 0, 2)], "Đường ngược chiều"),
    (3, [(0, 1, 0), (1, 2, 2), (0, 2, 5)], "Cạnh trọng số 0"),
    (4, [(0, 1, 0), (1, 2, 0), (2, 1, 0), (2, 3, 0)], "Chu trình chi phí 0"),
    (4, [(0, 2, 2), (0, 1, 2), (2, 3, 2), (1, 3, 2)], "Hai đường ngang nhau"),
    (
        5,
        [(0, 4, 30), (0, 2, 7), (0, 1, 1), (1, 2, 2), (2, 4, 1), (1, 4, 9), (4, 0, 6)],
        "Cải thiện nhiều lần",
    ),
    (2, [(0, 1, 10**12)], "Giá trị rất lớn"),
    (
        5,
        [(0, 1, 1), (1, 0, 8), (1, 3, 5), (3, 1, 2), (3, 4, 1)],
        "Cạnh ngược khác trọng số",
    ),
    (4, [], "Không có cạnh"),
    (
        6,
        [(0, 1, 1), (0, 2, 1), (1, 3, 1), (1, 4, 1), (2, 3, 1), (3, 5, 1), (4, 5, 1)],
        "Đổi hướng qua cạnh dư",
    ),
    (5, [(0, j, 3) for j in range(1, 5)], "Hình sao đồng trọng số"),
    (5, [(0, 1, 7), (1, 2, 2), (2, 3, 6), (3, 4, 1)], "Đường thẳng"),
    (4, [(x, y, 1) for x in range(4) for y in range(x + 1, 4)], "Đầy đủ đồng trọng số"),
]


def make(
    p,
    seed,
    i=-1,
    n=None,
    density=None,
    low=None,
    high=None,
    directed=None,
    connected=None,
    strings=None,
):
    r = Random(seed)
    k = int(p[1:])
    mst = 7 <= k <= 11
    pathcase = k in (14, 15)
    min_n = 2 if k in (13, 14, 15, 16) else 1
    edge = 10 <= i < 25
    fixed = edge and not pathcase and k != 10
    example = 0 <= i < 3
    if example:
        vsample = [["A", "B"], [1, 2, 3], ["A", "B", "C", "D"]][i]
        n = len(vsample)
        edges = [
            [(0, 1, 5)],
            [(0, 2, 8), (0, 1, 2), (1, 2, 3)],
            [(0, 1, 1), (0, 2, 1), (1, 3, 2), (2, 3, 2)],
        ][i]
        fixed = True
    elif fixed:
        n, edges, _ = special[i - 10]
        if k in (7, 8) and i == 16:
            edges = [(0, 1, 1), (0, 3, 2), (1, 2, 2)]
        n = max(n, min_n)
    if n is None:
        n = 2 + i % 5 if 0 <= i < 10 else 10 if i >= 45 else r.randint(4, 10)
        if pathcase and edge:
            n = 2 if i == 10 else 4 + (i % 5)
        if k == 10 and edge:
            n = i % 8 + 1
    if strings is None:
        strings = seed % 2 == 0
    if density is None:
        density = 0.18 + 0.12 * (seed % 6) if i < 45 else 0.94
    if low is None:
        low = -8 if mst else 0
    if high is None:
        high = 20
    if directed is None:
        directed = not mst
    if connected is None:
        connected = (pathcase and n < 3) or i < 10 or i >= 45 or seed % 3 != 1
    if not (
        min_n <= n <= 10
        and 0 <= density <= 1
        and (-(10**15) if mst else 0) <= low <= high <= 10**15
    ):
        raise ValueError("Kiểm tra số đỉnh, mật độ và miền trọng số.")
    if mst and directed and k != 10:
        raise ValueError("MST cần đồ thị vô hướng.")
    if pathcase and (high < 1 or (not connected and n < 3)):
        raise ValueError("Cần ít nhất một cạnh dương và đủ đỉnh.")
    vs = r.sample(range(1, 100), n)
    if strings:
        vs = r.sample(list("ABCDEFGHIJKLMNOPQRSTUVWXYZ"), n)
    if i in (16, 21, 24):
        vs = sorted(vs)
    if example:
        vs = vsample
    s, z = vs[0], vs[-1]
    insertion = list(reversed(vs))
    if not example:
        Random(seed + 54321).shuffle(insertion)
    if k == 10:
        if example:
            return dict(
                component=dict(zip(vs, [[3, 8], [4, 7, 4], [2, 2, 9, 9]][i])), u=s, v=z
            )
        m = 1 if i == 10 else min(n, 2) if i in (11, 12, 13) else r.randint(1, n)
        ids = r.sample(range(-90, 100), m)
        if strings and seed % 4 == 0:
            ids = list(map(str, ids))
        return dict(
            component={x: ids[j % m] for j, x in enumerate(insertion)},
            u=s,
            v=s if i == 14 else z,
        )
    g = {v: {} for v in insertion}

    def put(x, y, w):
        g[vs[x]][vs[y]] = w
        if not directed:
            g[vs[y]][vs[x]] = w

    if fixed:
        for x, y, w in edges:
            put(x, y, -w if mst and i in (13, 17, 19) else w)
    else:
        size = n if connected else max(1, n - 1)
        for x in range(size):
            for y in range(size):
                if (x != y if directed else x < y) and r.random() < density:
                    put(x, y, r.randint(low, high))
        if connected:
            for y in range(1, n):
                put(r.randrange(y), y, r.randint(low, high))
        if pathcase:
            path = vs[: size if edge else r.randint(2, size)]
            for j in range(len(path) - 1):
                w = r.randint(max(1, low), high)
                if edge:
                    w = 1 if j == (i - 10) % 3 or i == 14 else 3 + j + i
                if i == 18:
                    w = 10**12 + j
                put(j, j + 1, w)
    if example:
        if k == 2:
            return dict(graph=g, start=s, limit=[4, 5, 1][i])
        if k == 3:
            return dict(graph=g, start=s, destinations=vs[1:])
        if k == 7:
            return dict(graph=g, visited=set(vs[:1]))
        if k == 6:
            return dict(graph=g, start=s, end=z, via=vs[1])
        if pathcase:
            path = vs if i != 2 else ["A", "B", "D"]
    if k == 1:
        return dict(graph=g, start=s, end=s if i == 22 else z)
    if k == 2:
        d = distances(g, s)[0][z]
        return dict(
            graph=g,
            start=s,
            limit=0 if i == 15 else d if i in (14, 16, 18) else r.randint(0, 30),
        )
    if k == 3:
        return dict(
            graph=g,
            start=s,
            destinations=(
                []
                if i == 17
                else (
                    vs[1:3]
                    if i == 16
                    else r.sample(vs, r.randint(1, n)) if i not in (11, 12) else [z]
                )
            ),
        )
    if k in (4, 8):
        return dict(graph=g, start=s)
    if k == 6:
        return dict(
            graph=g, start=s, end=z, via=s if i == 14 else z if i == 16 else vs[1 % n]
        )
    if k == 7:
        return dict(
            graph=g,
            visited=set(
                vs[
                    : (
                        0
                        if i == 14
                        else n if i == 15 else 2 if i == 16 else r.randint(1, n)
                    )
                ]
            ),
        )
    if k in (13, 16):
        return {
            ("graph" if k == 16 else "residual"): (
                g if k == 16 else build_residual_graph(g)
            ),
            "source": s,
            "sink": z,
        }
    if pathcase:
        a = dict(residual=build_residual_graph(g), path=path)
        if k == 15:
            b = find_bottleneck(**a)
            a["delta"] = b if seed % 2 or edge else max(1, b // 2)
        return a
    return dict(graph=g)
