"""Reference walkthroughs for G01–G16. All modified state is private to one trace."""

from . import reference as ref

INF = float("inf")


def show(n):
    return "∞" if n == INF else str(n)


def pairs(path):
    return list(zip(path, path[1:]))


def classic(pid, g, a, draw):
    if pid <= "G06":
        return shortest(pid, g, a, draw)
    if pid <= "G08":
        return prim(pid, g, a, draw)
    if pid <= "G11":
        return kruskal(pid, g, a, draw)
    return flow(pid, g, a, draw)


def shortest(pid, g, a, draw):
    matrix = []

    def run(source):
        dist = dict.fromkeys(g, INF)
        dist[source] = 0
        done = set()
        prev = {}

        def snapshot(text, active=None):
            draw(
                text,
                done,
                [(u, v) for v, u in prev.items()],
                values=dist,
                caption=f"Khoảng cách từ {source}",
                active=active,
            )

        snapshot(f"Đặt d[{source}] = 0. Các đỉnh còn lại có khoảng cách tạm thời ∞.")
        while len(done) < len(g):
            u = min(g.keys() - done, key=lambda v: (dist[v], v))
            if dist[u] == INF:
                snapshot(
                    "Các đỉnh chưa chốt đều có khoảng cách ∞. Không còn đường nào từ nguồn đến chúng."
                )
                break
            done.add(u)
            snapshot(
                f"Chốt {u} vì d[{u}] = {dist[u]} nhỏ nhất trong các đỉnh chưa chốt."
            )
            for v, w in g[u].items():
                old = dist[v]
                candidate = dist[u] + w
                if candidate < old:
                    dist[v] = candidate
                    prev[v] = u
                    note = f"Giảm d[{v}] từ {show(old)} xuống {candidate}, ghi đỉnh trước là {u}."
                else:
                    note = f"Giữ d[{v}] = {old} vì {candidate} ≥ {old}."
                snapshot(
                    f"Xét {u} → {v}. {dist[u]} + {w} = {candidate}. {note}", (u, v)
                )
        return dist, prev

    def route(prev, s, t):
        path = [t]
        while path[-1] != s:
            if path[-1] not in prev:
                return []
            path.append(prev[path[-1]])
        return path[::-1]

    if pid == "G05":
        order = sorted(g)
        for s in order:
            d, _ = run(s)
            matrix.append([d[v] for v in order])
            draw(f"Ghi hàng của {s}. Thứ tự cột là {order}.", {s}, matrix=matrix)
        return matrix

    s = a["start"]
    d, prev = run(s)
    path = []
    marked = []
    caption = f"Khoảng cách từ {s}"
    if pid == "G01":
        end = a["end"]
        path = route(prev, s, end)
        if path:
            for i in range(len(path) - 1, 0, -1):
                draw(
                    f"Truy ngược từ {path[i]} về {path[i-1]}.",
                    path[i - 1 :],
                    pairs(path[i - 1 :]),
                    values=d,
                    caption=caption,
                )
        result = (d[end], path)
        text = (
            f"Đường đi {path} có tổng trọng số {d[end]}."
            if path
            else f"Không có đường từ {s} tới {end}."
        )
    elif pid == "G02":
        limit = a["limit"]
        result = sorted(v for v in g if v != s and d[v] <= limit)
        marked = result
        text = f"Loại nguồn {s}, giữ khoảng cách ≤ {limit} rồi sắp xếp nhãn. Thu được {result}."
    elif pid in ("G03", "G04"):
        nearest = pid == "G03"
        pool = a["destinations"] if nearest else g.keys() - {s}
        valid = sorted(v for v in pool if d[v] != INF)
        draw(
            f"Các ứng viên có thể tới được là {valid}.",
            valid,
            values=d,
            caption=caption,
        )
        if valid:
            vertex = min(valid, key=lambda x: (d[x] if nearest else -d[x], x))
            result = (vertex, d[vertex])
            path = route(prev, s, vertex)
            criterion = "nhỏ" if nearest else "lớn"
            text = f"Chọn {vertex} có khoảng cách {criterion} nhất bằng {d[vertex]}. Khi hòa, lấy nhãn nhỏ nhất."
        else:
            result = (None, INF)
            text = "Không có đỉnh nào thỏa mãn điều kiện."
    else:
        via, end = a["via"], a["end"]
        first = d[via]
        draw(
            f"Chặng {s} → {via} tốn {show(first)}. Tiếp tục từ {via}.",
            [via],
            pairs(route(prev, s, via)),
        )
        second, back = run(via)
        result = first + second[end]
        if result != INF:
            path = route(prev, s, via) + route(back, via, end)[1:]
        text = f"Cộng hai chặng qua {via}. {show(first)} + {show(second[end])} = {show(result)}."
        d = second
        caption = f"Khoảng cách từ {via}"
    draw(text, path or marked, pairs(path), values=d, caption=caption)
    return result


def prim(pid, g, a, draw):
    single = pid == "G07"
    seen = set(a["visited"]) if single else {a["start"]}
    chosen = []
    total = 0
    draw(
        f"Tập đỉnh ban đầu là {sorted(seen)}. Chỉ xét cạnh có đúng một đầu trong tập.",
        seen,
    )
    while len(seen) < len(g) or single:
        candidates = sorted(
            (w, u, v) for u in seen for v, w in g[u].items() if v not in seen
        )
        if not candidates:
            draw(
                (
                    "Không có cạnh nào qua biên."
                    if single
                    else "Không thể nối các đỉnh còn lại. Đồ thị không liên thông."
                ),
                seen,
                chosen,
            )
            return None if single else (INF, [])
        w, u, v = candidates[0]
        draw(
            f"Có {len(candidates)} cạnh qua biên. Bộ (trọng số, u, v) nhỏ nhất là {(w,u,v)}.",
            seen,
            chosen,
            active=(u, v),
        )
        chosen.append((u, v))
        if single:
            draw(
                f"Trả cạnh {(u,v,w)} theo thứ tự đầu trong, đầu ngoài, trọng số.",
                seen,
                chosen,
            )
            return u, v, w
        seen.add(v)
        total += w
        draw(
            f"Thêm {v} qua cạnh {u} – {v}, trọng số {w}. Tổng hiện tại bằng {total}.",
            seen,
            chosen,
        )
    draw(
        f"Đã nối đủ {len(g)} đỉnh bằng {len(chosen)} cạnh. Tổng bằng {total}.",
        seen,
        chosen,
    )
    return total, [(u, v, g[u][v]) for u, v in chosen]


def kruskal(pid, g, a, draw):
    comp = dict(a["component"]) if pid == "G10" else {u: u for u in g}
    tree = []

    def snapshot(text, active=None):
        draw(
            text,
            {v for e in tree for v in e},
            tree,
            active=active,
            values=comp,
            caption="Mã thành phần",
        )

    if pid == "G10":
        u, v = a["u"], a["v"]
        old, target = comp[v], comp[u]
        snapshot(f"So sánh mã của {u} ({target}) với mã của {v} ({old}).")
        if target == old:
            snapshot("Hai đỉnh đã cùng thành phần. Giữ nguyên dictionary.")
            return False
        for x in comp:
            if comp[x] == old:
                comp[x] = target
                snapshot(f"Đỉnh {x} thuộc nhóm của {v}. Đổi mã {old} thành {target}.")
        snapshot("Đã gộp toàn bộ thành phần của v vào thành phần của u.")
        return True
    edges = ref.get_sorted_edges(g)
    if pid == "G09":
        draw("Mỗi cạnh vô hướng chỉ lấy một lần với u < v.")
        collected = []
        for u, row in g.items():
            for v, w in row.items():
                if u < v:
                    collected.append((u, v))
                    draw(
                        f"Giữ {(u,v,w)} và bỏ qua chiều ngược.",
                        (),
                        collected,
                        active=(u, v),
                    )
        draw(
            "Sắp xếp theo trọng số tăng dần, sau đó theo u và v.",
            g,
            [(u, v) for u, v, w in edges],
        )
        return edges
    snapshot(
        "Ban đầu mỗi đỉnh là một thành phần riêng. Xét các cạnh theo (trọng số, u, v)."
    )
    total = 0
    for u, v, w in edges:
        if comp[u] == comp[v]:
            snapshot(
                f"Bỏ {u} – {v} vì hai đầu đã cùng thành phần. Thêm cạnh này sẽ tạo chu trình.",
                (u, v),
            )
            continue
        snapshot(f"Xét {u} – {v}, trọng số {w}. Mã {comp[u]} khác {comp[v]}.", (u, v))
        ref.merge_components(comp, u, v)
        tree.append((u, v))
        total += w
        snapshot(f"Chọn cạnh và gộp hai thành phần. Tổng mới là {total}.")
        if len(tree) == len(g) - 1:
            break
    if len(tree) != len(g) - 1:
        snapshot(f"Chỉ chọn được {len(tree)} cạnh, cần {len(g)-1}. Không có cây khung.")
        return INF, []
    snapshot(f"Đủ {len(tree)} cạnh, tổng trọng số bằng {total}.")
    return total, [(u, v, g[u][v]) for u, v in tree]


def flow(pid, g, a, draw):
    r = {u: row.copy() for u, row in g.items()}

    def snap(text, seen=(), chosen=(), active=None):
        draw(text, seen, chosen, graph=r, active=active)

    def bfs():
        s, t = a["source"], a["sink"]
        q = [[s]]
        seen = {s}
        snap(f"Bắt đầu BFS từ {s}. Chỉ đi theo cạnh có sức chứa dư dương.", seen)
        for i, path in enumerate(q):
            u = path[-1]
            if u == t:
                snap(
                    f"Đã lấy {t} khỏi hàng đợi. Đường tăng luồng là {path}.",
                    path,
                    pairs(path),
                )
                return path
            new = []
            for v in sorted(r[u]):
                if r[u][v] > 0 and v not in seen:
                    seen.add(v)
                    q.append(path + [v])
                    new.append(v)
            waiting = [p[-1] for p in q[i + 1 :]]
            snap(
                f"Lấy {u} ra, thêm {new}. Hàng đợi còn {waiting}.",
                seen,
                pairs(path) + [(u, v) for v in new],
            )
        snap("Hàng đợi rỗng. Không còn đường tăng luồng.", seen)
        return []

    def bottleneck(path):
        delta = INF
        for u, v in pairs(path):
            delta = min(delta, r[u][v])
            snap(
                f"Xét {u} → {v} còn {r[u][v]}. Giá trị nhỏ nhất đến đây là {delta}.",
                path,
                pairs(path),
                (u, v),
            )
        return delta

    def update(path, delta):
        for u, v in pairs(path):
            r[u][v] -= delta
            r[v][u] += delta
            snap(
                f"Đẩy {delta} qua {u} → {v}. Chiều thuận còn {r[u][v]}, chiều ngược tăng lên {r[v][u]}.",
                path,
                pairs(path),
                (u, v),
            )

    if pid == "G12":
        snap("Sao chép từng danh sách kề và giữ cả các cạnh có sức chứa 0.")
        for u in g:
            for v in g[u]:
                if u not in r[v]:
                    r[v][u] = 0
                    text = f"Thêm {v} → {u} với sức chứa dư 0."
                else:
                    text = f"Đã có {v} → {u}. Giữ nguyên sức chứa {r[v][u]}."
                snap(text, [u, v], active=(v, u))
        snap("Mọi cạnh đã có chiều ngược. Đồ thị gốc được giữ nguyên.")
        return r
    if pid == "G13":
        return bfs()
    if pid in ("G14", "G15"):
        path = a["path"]
        snap(f"Xét đường {path}.", path, pairs(path))
        if pid == "G14":
            return bottleneck(path)
        update(path, a["delta"])
        snap("Đã cập nhật đồ thị dư tại chỗ. Hàm trả về None.", path)
        return None
    r = ref.build_residual_graph(g)
    total = 0
    snap("Tạo đồ thị dư, khởi tạo tổng luồng bằng 0.")
    while path := bfs():
        delta = bottleneck(path)
        update(path, delta)
        total += delta
        snap(f"Tăng thêm {delta}. Tổng luồng hiện tại là {total}.", path, pairs(path))
    snap(f"Không còn đường tăng luồng nên luồng cực đại bằng {total}.")
    return total, r
