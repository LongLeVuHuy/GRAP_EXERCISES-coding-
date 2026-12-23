"""Snapshots for the reference walkthrough. No learner code or execution state."""

from . import reference as ref
from .classic_trace import classic


def pairs(nodes):
    return list(zip(nodes, nodes[1:]))


def trace(pid, args):
    g = (
        {u: {} for u in args["component"]}
        if pid == "G10"
        else args.get("residual", args.get("graph"))
    )
    frames = []

    def frame(
        text,
        seen=(),
        chosen=(),
        *,
        graph=g,
        cut=None,
        removed=None,
        active=None,
        values=None,
        caption="",
        matrix=None,
    ):
        # Snapshot mutable structures immediately. Vertex labels stay strings in the UI.
        directed = pid.startswith(("MF", "D", "X5", "B04")) or (
            pid.startswith("G") and not "G07" <= pid <= "G11"
        )
        selected = set(chosen)
        edges = []
        for u, row in graph.items():
            for v in row:
                if not directed and u > v:
                    continue
                w = None if isinstance(row, list) else row[v]
                state = "normal"
                if w == 0 and (pid.startswith("MF") or "G12" <= pid <= "G16"):
                    state = "zero"
                if (u, v) in selected or (not directed and (v, u) in selected):
                    state = "chosen"
                if active == (u, v) or (not directed and active == (v, u)):
                    state = "active"
                if removed == {u, v}:
                    state = "removed"
                edges.append([str(u), str(v), "" if w is None else str(w), state])
        nodes = [
            [
                str(u),
                (
                    ("S" if u in cut else "T")
                    if cut is not None
                    else ("seen" if u in seen else "normal")
                ),
            ]
            for u in graph
        ]
        state = dict(text=text, nodes=nodes, edges=edges, directed=directed)
        if values is not None:
            state["caption"] = caption
            state["values"] = {
                str(k): "∞" if v == float("inf") else str(v) for k, v in values.items()
            }
        if matrix is not None:
            state["matrix"] = [
                ["∞" if n == float("inf") else str(n) for n in row] for row in matrix
            ]
        frames.append(state)

    if pid.startswith(("B", "XM", "XP")):
        from .basics.walk import walk

        result = walk(pid, args, frame)
        frames[-1]["result"] = result
    elif pid.startswith(("D", "T", "X")):
        from .foundations.walk import walk

        result = walk(pid, args, frame)
        frames[-1]["result"] = result
    elif pid.startswith("G"):
        result = classic(pid, g, args, frame)
        frames[-1]["result"] = repr(result)
    elif pid.startswith("EH"):
        if pid <= "EH03":
            frame("Bắt đầu kiểm tra từng điều kiện của dãy đỉnh đã cho.")
        _paths(pid, g, args, frame)
    elif pid.startswith("MST"):
        if pid != "MST03":
            frame(f"Với {len(g)} đỉnh, một cây khung cần {len(g)-1} cạnh.")
        _trees(pid, g, args, frame)
    elif pid.startswith("MF"):
        _flows(pid, g, args, frame)
    else:
        raise ValueError("Chưa có mô phỏng cho bài này.")
    return frames


def _paths(pid, g, a, frame):
    if pid in ("EH01", "EH02", "EH03"):
        p = a["path"]
        frame(f"Xét dãy {p!r}.")
        if pid == "EH01":
            if not p or p[0] != p[-1] or p[0] not in g:
                return frame(
                    "False. Cần một dãy không rỗng, bắt đầu và kết thúc tại cùng một đỉnh hợp lệ."
                )
        else:
            cycle = pid == "EH03"
            if cycle and (len(g) < 3 or not p or p[0] != p[-1]):
                return frame("False. Chu trình cần ít nhất ba đỉnh và phải khép kín.")
            body = p[:-1] if cycle else p
            if len(body) != len(g) or set(body) != set(g):
                return frame(
                    "False. Phải có đủ mỗi đỉnh đúng một lần trước khi khép chu trình."
                    if cycle
                    else "False. Mỗi đỉnh phải xuất hiện đúng một lần."
                )
        used = []
        for u, v in pairs(p):
            if v not in g[u]:
                return frame(
                    f"False. Không có cạnh {u} – {v}.", p[: len(used) + 1], used
                )
            if pid == "EH01" and ((v, u) in used or (u, v) in used):
                return frame(
                    f"False. Đã đi qua cạnh vô hướng {u} – {v}.",
                    p[: len(used) + 1],
                    used,
                )
            used.append((u, v))
            frame(
                f"Đi qua {u} – {v}. Đã kiểm tra {len(used)} cạnh.",
                p[: len(used) + 1],
                used,
            )
        if pid == "EH01" and 2 * len(used) != sum(map(len, g.values())):
            return frame("False. Vẫn còn cạnh chưa đi qua.", p, used)
        return frame("True. Dãy thỏa mãn tất cả điều kiện.", p, used)

    s = a["start"]
    path = [s]
    frame(f"Bắt đầu tại {s}.", path)
    if pid == "EH04":
        odd = [u for u in g if len(g[u]) % 2]
        if odd and (len(odd) != 2 or s not in odd):
            return frame(
                f"Các đỉnh bậc lẻ là {odd}. Không thể xuất phát từ {s}. Trả về []."
            )
        todo = {u: list(row) for u, row in g.items()}
        taken = []
        rev = []
        while path:
            u = path[-1]
            if not todo[u]:
                rev.append(path.pop())
                frame(
                    f"{u} hết cạnh chưa đi. Lấy khỏi ngăn xếp và ghi vào dãy đảo {rev}.",
                    path + rev,
                    taken,
                )
                continue
            v = todo[u].pop()
            if (v, u) in taken or (u, v) in taken:
                continue
            path.append(v)
            taken.append((u, v))
            frame(f"Đi qua {u} – {v}. Ngăn xếp hiện tại là {path}.", path + rev, taken)
        if 2 * len(taken) != sum(map(len, g.values())):
            return frame("Còn cạnh ở thành phần khác. Trả về [].", rev, taken)
        return frame(f"Đảo dãy để được đường Euler {rev[::-1]}.", rev, taken)

    def search(u):
        if len(path) == len(g):
            if s in g[u]:
                return True
            frame(f"Không có cạnh {u} – {s} để khép chu trình.", path, pairs(path))
            return False
        for v in g[u]:
            if v in path:
                continue
            path.append(v)
            frame(f"Thử thêm {v}. Đường hiện tại là {path}.", path, pairs(path))
            if search(v):
                return True
            path.pop()
            frame(f"Quay lui, bỏ {v} để thử nhánh khác từ {u}.", path, pairs(path))
        return False

    if len(g) >= 3 and search(s):
        path.append(s)
        frame(f"Khép chu trình {path}.", path, pairs(path))
    else:
        frame("Không có chu trình Hamilton. Trả về [].")


def _trees(pid, g, a, frame):
    if pid == "MST03":
        u, v = a["u"], a["v"]
        h = {x: d.copy() for x, d in g.items()}
        del h[u][v], h[v][u]
        removed = {u, v}
        seen = {u}
        chosen = []
        total = 0
        frame(
            f"Xóa cả hai chiều của cạnh {u} – {v}. Bắt đầu Prim tại {u}.",
            seen,
            removed=removed,
        )
        while len(seen) < len(g):
            e = ref.select_min_edge(h, seen)
            if e is None:
                return frame(
                    'Không còn cạnh nối tới phần chưa thăm. Trả về float("inf").',
                    seen,
                    chosen,
                    removed=removed,
                )
            x, y, w = e
            chosen.append((x, y))
            seen.add(y)
            total += w
            frame(
                f"Chọn {x} – {y} có trọng số {w}. Tổng hiện tại bằng {total}.",
                seen,
                chosen,
                removed=removed,
            )
        return frame(
            f"Cây khung nhỏ nhất sau khi xóa cạnh có tổng trọng số {total}.",
            seen,
            chosen,
            removed=removed,
        )
    edges = a["edges"]
    if len(edges) != len(g) - 1:
        return frame(f"False. Cần {len(g)-1} cạnh nhưng nhận được {len(edges)}.")
    adj = {u: [] for u in g}
    chosen = []
    for u, v, w in edges:
        if u not in g or v not in g[u] or g[u][v] != w:
            return frame(f"False. Cạnh {(u,v,w)} không khớp với đồ thị.", (), chosen)
        if v in adj[u]:
            return frame(f"False. Cạnh {u} – {v} bị lặp.", (), chosen)
        adj[u].append(v)
        adj[v].append(u)
        chosen.append((u, v))
        frame(f"Cạnh {(u,v,w)} tồn tại, đúng trọng số và chưa bị lặp.", (), chosen)
    queue = [next(iter(g))]
    for u in queue:
        queue.extend(v for v in adj[u] if v not in queue)
        frame(
            f"Duyệt từ {u} trên các cạnh đề xuất. Đã tìm thấy {len(queue)}/{len(g)} đỉnh.",
            queue,
            chosen,
        )
    if len(queue) != len(g):
        return frame(
            "False. Các cạnh đề xuất không nối được tất cả các đỉnh.", queue, chosen
        )
    if pid == "MST01":
        return frame(
            "True. Đồ thị con liên thông và có đúng n − 1 cạnh.", queue, chosen
        )
    total = sum(e[2] for e in edges)
    chosen = []
    best, tree = ref.kruskal(g)
    for u, v, w in tree:
        chosen.append((u, v))
        frame(
            f"Kruskal chọn {u} – {v}, trọng số {w}.",
            set(x for e in chosen for x in e),
            chosen,
        )
    frame(
        f"{total==best}. Cây đề xuất có tổng {total}, giá trị tối ưu là {best}.",
        queue,
        chosen,
    )


def _flows(pid, g, a, frame):
    if pid == "MF02":
        S = a["S"]
    else:
        s = a["source"]
        residual = g if pid == "MF01" else ref.build_residual_graph(g)
        frame(f"Bắt đầu với đồ thị dư tại {s}.", [s], graph=residual)
        if pid == "MF03":
            flow = 0
            while path := ref.find_augmenting_path(residual, s, a["sink"]):
                delta = ref.find_bottleneck(residual, path)
                frame(
                    f"Đường tăng luồng {path}. Nút thắt bằng {delta}.",
                    path,
                    pairs(path),
                    graph=residual,
                )
                ref.update_residual(residual, path, delta)
                flow += delta
                frame(
                    f"Giảm chiều thuận, tăng chiều ngược thêm {delta}. Tổng luồng bằng {flow}.",
                    path,
                    graph=residual,
                )
        queue = [s]
        chosen = []
        for u in queue:
            for v, w in residual[u].items():
                if w > 0 and v not in queue:
                    queue.append(v)
                    chosen.append((u, v))
                    frame(
                        f"Đi từ {u} tới {v} vì sức chứa dư bằng {w} > 0.",
                        queue,
                        chosen,
                        graph=residual,
                    )
        S = set(queue)
        if pid == "MF01":
            return frame(f"Các đỉnh đến được từ {s} là {S}.", S, chosen)
    chosen = []
    total = 0
    frame(f"Trên mạng gốc, S = {S} và T = {set(g)-S}.", cut=S)
    for u in sorted(S):
        for v, w in g[u].items():
            if v not in S:
                total += w
                chosen.append((u, v))
                frame(
                    f"Cạnh {u} → {v} đi từ S sang T. Cộng {w}, được {total}.",
                    chosen=chosen,
                    cut=S,
                )
    frame(
        f"Sức chứa lát cắt bằng {total}."
        + (
            f" Giá trị này bằng luồng cực đại {flow} nên lát cắt là nhỏ nhất."
            if pid == "MF03"
            else ""
        ),
        chosen=chosen,
        cut=S,
    )
