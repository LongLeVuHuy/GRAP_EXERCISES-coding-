from copy import deepcopy
from . import updates
from .solvers import funcs, initialize_dijkstra, select_min_vertex, relax_edge
from .. import reference as ref


def walk(pid, args, frame):
    a = deepcopy(args)
    graph = a.get("graph")
    if graph is None:
        graph = {v: {} for v in next(iter(a.values()))}
        if pid == "D04":
            graph[a["u"]][a["v"]] = a["weight"]
        if pid == "D07":
            for v, u in a["parent"].items():
                if u is not None:
                    graph[u][v] = None

    def step(*pos, **kw):
        kw.setdefault("graph", graph)
        frame(*pos, **kw)

    step("Đọc dữ liệu ban đầu.")
    if pid in ("T05", "D01"):
        path = a["path"]
        edges = []
        total = 0
        if not path or path[0] not in graph:
            step("Thiếu đỉnh bắt đầu hợp lệ.")
        else:
            for u, v in zip(path, path[1:]):
                if v not in graph[u]:
                    step(f"Không có cạnh từ {u} đến {v}.", path, edges)
                    break
                if pid == "T05" and ((u, v) in edges or (v, u) in edges):
                    step(f"Cạnh {u} – {v} đã được dùng.", path, edges, active=(u, v))
                    break
                edges.append((u, v))
                if pid == "D01":
                    total += graph[u][v]
                step(
                    f"Tới {v}. "
                    + (
                        f"Tổng chi phí = {total}."
                        if pid == "D01"
                        else f"Đã dùng {len(edges)}/{sum(map(len,graph.values()))//2} cạnh."
                    ),
                    path[: len(edges) + 1],
                    edges,
                    active=(u, v),
                )
            else:
                step("Đã xét hết dãy đỉnh.", path, edges)
    elif pid == "D07":
        u = a["end"]
        edges = []
        seen = []
        while u is not None:
            seen.append(u)
            step(f"Lần ngược từ đích: {seen}.", seen, edges)
            if u == a["start"]:
                break
            v = a["parent"][u]
            if v is None:
                step("Gặp None trước khi tới nguồn.", seen, edges)
            else:
                edges.append((v, u))
            u = v
    elif pid.startswith("D"):
        if "distance" in a:
            d, p, seen = a["distance"], a.get("parent", {}), a.get("visited", set())
        else:
            d, p, seen = initialize_dijkstra(graph, a["start"])
            step(
                "Đặt nguồn bằng 0, các đỉnh khác bằng ∞. Chưa có đỉnh cha.",
                values=d,
                caption="Khoảng cách",
            )

        def state(text, active=None):
            step(
                text,
                seen,
                [(u, v) for v, u in p.items() if u is not None],
                active=active,
                values=d,
                caption="Khoảng cách",
            )

        if pid != "D02":
            state(f"Đã chốt: {sorted(seen)}.")
            while True:
                if pid in ("D04", "D05"):
                    u = a["u"]
                else:
                    u = select_min_vertex(d, seen)
                    if u is None:
                        state("Không còn ứng viên hữu hạn chưa chốt.")
                        break
                    if pid != "D03":
                        seen.add(u)
                    state(
                        f"Chọn {u} với khoảng cách {d[u]}, ưu tiên nhãn nhỏ nhất khi hòa."
                    )
                    if pid == "D03":
                        break
                for v, w in graph[u].items():
                    if v in seen:
                        state(f"Bỏ qua {v} vì đã chốt.", (u, v))
                        continue
                    old = d[v]
                    change = relax_edge(d, p, u, v, w)
                    state(
                        f"{d[u]} + {w} {'<' if change else '≥'} {old}. "
                        + (f"Đặt cha của {v} là {u}." if change else "Giữ nguyên."),
                        (u, v),
                    )
                if pid != "D08":
                    break
    elif pid.startswith(("T", "X3")):
        active = [u for u in graph if graph[u]] if pid == "T04" else list(graph)
        stack = pid in ("T02", "X3D")
        todo = [a.get("start", active[0])] if active else []
        order = []
        seen = set()
        while todo:
            u = todo.pop(-1 if stack else 0)
            if u in seen:
                continue
            seen.add(u)
            order.append(u)
            todo.extend(
                v
                for v in sorted(graph[u], reverse=stack)
                if v not in seen and (stack or v not in todo)
            )
            step(
                f"Thăm {u}. "
                + ("Stack" if stack else "Hàng đợi")
                + f" = {todo}. Thứ tự = {order}.",
                seen,
            )
        if pid == "T04":
            step(
                f"Đến được {len(seen)}/{len(active)} đỉnh có cạnh. Có {sum(len(graph[u])%2 for u in graph)} đỉnh bậc lẻ.",
                seen,
                values={u: len(row) for u, row in graph.items()},
                caption="Bậc",
            )
        elif pid == "T03" or pid.startswith("X3"):
            step(f"Đến được {len(seen)}/{len(graph)} đỉnh.", seen)
            if pid.startswith("X3"):
                for u, v in zip(order, order[1:]):
                    step(
                        f"{u} và {v} "
                        + ("kề nhau." if v in graph[u] else "không kề nhau."),
                        seen,
                        active=(u, v),
                    )
                    if v not in graph[u]:
                        break
    elif pid.startswith("X4"):
        s, t = a["start"], a["end"]
        if pid == "X4D":
            graph[s].pop(t, None)
            graph[t].pop(s, None)
        else:
            graph = {
                u: {v: w for v, w in row.items() if w <= a["limit"]}
                for u, row in graph.items()
            }
        step(
            "Khoảng cách trên mạng đã lọc.",
            values=ref.distances(graph, s)[0],
            caption="Dijkstra",
        )
        for name, edges in [
            ("Prim", ref.prim(graph, s)[1]),
            ("Kruskal", ref.kruskal(graph)[1]),
        ]:
            for i, (u, v, w) in enumerate(edges):
                step(
                    f"{name} chọn cạnh {u} – {v} có trọng số {w}.",
                    chosen=[e[:2] for e in edges[: i + 1]],
                    active=(u, v),
                )
    else:
        s, t = a["source"], a["sink"]
        if pid == "X5B":
            graph[s].pop(t, None)
        else:
            graph = {
                u: {v: min(w, a["limit"]) for v, w in row.items()}
                for u, row in graph.items()
            }
        residual = ref.build_residual_graph(graph)
        while path := ref.find_augmenting_path(residual, s, t):
            delta = ref.find_bottleneck(residual, path)
            step(
                f"Tăng {delta} đơn vị theo {path}.",
                path,
                zip(path, path[1:]),
                graph=residual,
            )
            ref.update_residual(residual, path, delta)
        total, side, cut = funcs[pid](**args)
        step(f"Hết đường tăng. Luồng cực đại bằng {total}.", cut=side, chosen=cut)
    final = deepcopy(args)
    result = funcs[pid](**final)
    return repr(result) + "".join(f"\n{k} = {final[k]!r}" for k in updates.get(pid, []))
