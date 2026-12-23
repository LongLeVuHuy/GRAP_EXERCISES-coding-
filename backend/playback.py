"""Render real execution events without calling a reference solver."""

import reprlib
import json
from . import bank, judge, engine
from runner.wire import unpack

display = reprlib.Repr(
    maxdict=12,
    maxlist=24,
    maxtuple=24,
    maxset=24,
    maxstring=140,
    maxother=140,
    maxlevel=5,
)


def safe_text(value):
    return str(value).encode("utf8", "backslashreplace").decode("utf8")


def is_vertex(x, graph):
    return type(x) in (int, str) and x in graph


def base_graph(pid, args):
    if pid.startswith("B"):
        from problems.basics.walk import graph_for

        return graph_for(pid, args)
    if "graph" in args or "residual" in args:
        return args.get("graph", args.get("residual"))
    g = {v: {} for v in next(iter(args.values()))}
    if pid == "D04":
        g[args["u"]][args["v"]] = args["weight"]
    if pid == "D07":
        for v, u in args["parent"].items():
            if u is not None:
                g[u][v] = None
    return g


def adjacency(g):
    return type(g) == dict and all(
        type(u) in (int, str)
        and type(row) in (dict, list)
        and all(type(v) in (str, int) for v in row)
        for u, row in g.items()
    )


def view(pid, base, local, changed):
    directed = (
        pid.startswith(("D", "MF", "X5", "B04"))
        or pid.startswith("G")
        and not "G07" <= pid <= "G11"
    )
    graph = base
    graph_name = "đầu vào"
    # A learner may build a working copy using any variable name.
    copies = [
        k
        for k, v in local.items()
        if k not in ("graph", "residual") and v and adjacency(v) and set(v) == set(base)
    ]
    for key in ("residual", *reversed(copies), "graph", "g", "adj"):
        candidate = local.get(key)
        if adjacency(candidate):
            graph = candidate
            graph_name = key
            break
    # A broken symmetry is itself useful evidence. Preserve each remaining
    # arc, including a dangling reference to a deleted vertex.
    missing = {v for row in graph.values() for v in row if v not in graph}
    if missing:
        graph = {**graph, **{v: [] for v in missing}}
    if not directed:
        directed = any(
            u not in graph[v]
            or isinstance(row, dict)
            and (not isinstance(graph[v], dict) or graph[v][u] != row[v])
            for u, row in graph.items()
            for v in row
        )
    # Prefer named state. Keep the actual variable names visible, and allow
    # selecting any vertex collection manually, including unfamiliar names.
    groups = {}
    tables = {}
    scalar = {}
    for k, value in local.items():
        if type(value) in (list, set, tuple) and all(
            is_vertex(x, graph) for x in value
        ):
            groups[k] = list(map(safe_text, value))
        elif (
            type(value) == dict
            and value
            and all(
                is_vertex(u, graph) and type(x) in (int, float, str, bool, type(None))
                for u, x in value.items()
            )
        ):
            tables[k] = {safe_text(u): safe_text(x) for u, x in value.items()}
        elif is_vertex(value, graph):
            scalar[k] = safe_text(value)
    tracked = next(
        (
            k
            for k in (
                "$return",
                "visited",
                "seen",
                "order",
                "path",
                "ans",
                "result",
                "S",
                "queue",
                "stack",
            )
            if k in groups
        ),
        None,
    )
    if tracked is None:
        tracked = next(iter(groups), None)
    nodes = set(groups.get(tracked, []))
    focus_name = next(
        (k for k in ("u", "current", "cur", "node", "vertex", "v") if k in scalar), None
    )
    focus = scalar.get(focus_name)
    pair = (scalar.get("u"), scalar.get("v"))
    selected = set()

    def select(u, v):
        if is_vertex(u, graph) and is_vertex(v, graph):
            selected.add((u, v))
            if not directed:
                selected.add((v, u))

    for k in ("edges", "tree", "mst", "chosen", "$return"):
        if type(local.get(k)) in (list, set, tuple):
            for edge in local[k]:
                if type(edge) in (list, tuple) and len(edge) >= 2:
                    select(*edge[:2])
    if type(local.get("parent")) == dict:
        for v, u in local["parent"].items():
            select(u, v)
    path = local.get("path")
    if type(path) in (list, tuple):
        for u, v in zip(path, path[1:]):
            select(u, v)
    edges = []
    for u, row in graph.items():
        for v in row:
            if (
                not directed
                and v in graph
                and u in graph[v]
                and (str(u), type(u).__name__) > (str(v), type(v).__name__)
            ):
                continue
            w = row[v] if type(row) == dict else None
            x, y = safe_text(u), safe_text(v)
            color = "chosen" if (u, v) in selected else "normal"
            if pair == (x, y) or not directed and pair == (y, x):
                color = "active"
            edges.append([x, y, "" if w is None else safe_text(display.repr(w)), color])
    caption = next(
        (k for k in ("distance", "dist", "d", "component", "parent") if k in tables),
        next(iter(tables), None),
    )
    state = dict(
        directed=directed,
        edges=edges,
        nodes=[
            [
                safe_text(u),
                (
                    "active"
                    if safe_text(u) == focus
                    else "seen" if safe_text(u) in nodes else "normal"
                ),
            ]
            for u in graph
        ],
        graphName=graph_name,
        focus=focus_name,
        missing=[safe_text(v) for v in missing],
        tracked=tracked,
        groups=groups,
        tables=tables,
        scalars=scalar,
        variables={
            k: safe_text(repr(v)[:900] + ("…" if len(repr(v)) > 900 else ""))
            for k, v in local.items()
            if k != "$return"
        },
        changed=list(changed),
    )
    if pid == "B07":
        for matrix in local.values():
            if (
                type(matrix) == list
                and len(matrix) == len(base)
                and all(type(row) == list and len(row) == len(base) for row in matrix)
            ):
                state["matrix"] = [[safe_text(v) for v in row] for row in matrix]
                break
    if caption:
        state.update(caption=caption, values=tables[caption])
    return state


def playback(pid, code, text):
    problem = bank.problems[pid]
    err = engine.inspect_code(code, problem["template"])
    if err:
        return dict(frames=[], message=f"Dòng {err[2]} · {err[1]}", status=err[0])
    args = judge.parse(pid, text)
    base = base_graph(pid, args)
    if len(base) > 60 or sum(map(len, base.values())) > 400:
        raise ValueError("Hãy chọn ví dụ có tối đa 60 đỉnh và 400 mục kề để mô phỏng.")
    provided = bank.provided(pid)
    (result,) = engine.run(code, problem["function"], [args], provided, tracing=True)
    frames = []
    local = {}
    lines = code.splitlines()
    helpers = provided.splitlines()
    truncated = False
    budget = 6 * 1024 * 1024
    for event in result["events"]:
        if event is None:
            truncated = True
            break
        line, fn, helper, action, delta, deleted = event
        for k in deleted:
            local.pop(k, None)
        for k, v in delta.items():
            local[k] = (
                f"<{v[1]} …>"
                if isinstance(v, list) and v[0] == "stripped"
                else unpack(v)
            )
        state = view(pid, base, local, delta)
        source = helpers if helper else lines
        label = {
            "line": "Trước khi chạy",
            "exception": "Ngoại lệ",
            "return": "Rời hàm",
        }[action]
        state.update(
            text=f"{label} · {fn} · " + ("hàm có sẵn" if helper else f"dòng {line}"),
            line=None if helper else line,
            source=source[line - 1].strip() if 0 < line <= len(source) else "",
        )
        budget -= len(json.dumps(state))
        if budget < 0:
            truncated = True
            break
        frames.append(state)
    status = result["status"]
    message = {
        "TLE": "Quá thời gian. Có thể có vòng lặp vô hạn.",
        "OLE": "Vượt giới hạn đầu ra.",
        "MLE": "Vượt giới hạn bộ nhớ.",
        "RE": result.get("message", "Lỗi khi chạy.").strip().split("\n")[-1],
    }.get(status, "")
    if status == "OK" and frames:
        output = safe_text(display.repr(unpack(result["value"])))
        if truncated:
            message = "Kết quả cuối (sau phần đã ghi): " + output
        else:
            frames[-1]["result"] = output
    if truncated:
        message += " Đã đạt giới hạn ghi. Chỉ hiển thị các bước đầu."
    return dict(
        frames=frames, status=status, message=safe_text(message), truncated=truncated
    )
