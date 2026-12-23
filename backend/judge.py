import ast, math, pprint, random
from . import bank
from .engine import inspect_code, run, unpack, TIME, MEM, SIZE

WEIGHTS = {"Basic": 2, "Normal": 2, "Edge Cases": 2, "Random": 2, "Challenge": 2}


class Infinity(ast.NodeTransformer):
    def visit_Name(self, node):
        return ast.Constant(math.inf) if node.id == "inf" else node

    def visit_Call(self, node):
        if (
            isinstance(node.func, ast.Name)
            and node.func.id == "float"
            and not node.keywords
            and len(node.args) == 1
            and isinstance(node.args[0], ast.Constant)
            and node.args[0].value == "inf"
        ):
            return ast.Constant(math.inf)
        return node


def parse(pid, text):
    if len(text) > 16000:
        raise ValueError("Input quá dài")
    args = {}
    for s in ast.parse(text).body:
        if (
            not isinstance(s, ast.Assign)
            or len(s.targets) != 1
            or not isinstance(s.targets[0], ast.Name)
        ):
            raise ValueError("Dùng tên = Python literal")
        k = s.targets[0].id
        if k in args:
            raise ValueError("Trùng tham số")
        if k == "distance":
            s.value = Infinity().visit(s.value)
        for node in ast.walk(s.value):
            if isinstance(node, ast.Dict):
                keys = [ast.literal_eval(key) for key in node.keys]
                if len(keys) != len(set(keys)):
                    raise ValueError("Khóa hoặc cạnh trùng")
        args[k] = ast.literal_eval(s.value)
    keys = [a.arg for a in ast.parse(bank.problems[pid]["template"]).body[0].args.args]
    if set(keys) != set(args):
        raise ValueError("Cần " + ", ".join(keys))
    args = {k: args[k] for k in keys}
    bank.check(pid, args)
    return args


def show(args):
    return "\n".join(
        k + " = " + pprint.pformat(v, width=57, sort_dicts=False)
        for k, v in args.items()
    )


def diff(a, b, path="result"):
    if type(a) != type(b):
        yield [path + " · kiểu", type(a).__name__, type(b).__name__]
    elif type(a) == dict:
        for k in a.keys() | b.keys():
            p = f"{path}[{k!r}]"
            if k not in a or k not in b:
                yield [p, repr(a[k]) if k in a else "∅", repr(b[k]) if k in b else "∅"]
            else:
                yield from diff(a[k], b[k], p)
    elif type(a) in (list, tuple):
        if a != b and sorted(map(repr, a)) == sorted(map(repr, b)):
            yield [path + " · thứ tự", repr(a), repr(b)]
        for i in range(max(len(a), len(b))):
            p = f"{path}[{i}]"
            if i >= min(len(a), len(b)):
                yield [
                    p,
                    repr(a[i]) if i < len(a) else "∅",
                    repr(b[i]) if i < len(b) else "∅",
                ]
            else:
                yield from diff(a[i], b[i], p)
    elif a != b:
        yield [path, repr(a), repr(b)]


def visual(pid, args, val, after):
    g = next(iter(args.values()))
    if pid in ("B04", "B06", "B07"):
        from problems.basics.walk import graph_for

        g = graph_for(pid, args)
    if pid == "G10" or type(g) == list:
        return {}
    edges = []
    cost = None
    nodes = []
    try:
        left, right = [], []
        if pid.startswith("EH") or pid in ("D01", "T05"):
            nodes = args.get("path", val)
        if pid.startswith("MST"):
            edges = args.get("edges", [(args["u"], args["v"])] if "u" in args else [])
        if pid == "MF01" and type(val) == set:
            left = list(map(str, val))
        if pid == "MF02":
            left = list(map(str, args["S"]))
            right = list(map(str, set(g) - args["S"]))
            edges = [(u, v) for u in args["S"] for v in g[u] if v not in args["S"]]
        if pid == "MF03" and val:
            s, t, cost = val
            left = list(map(str, s))
            right = list(map(str, t))
            edges = [(u, v) for u in s for v in g[u] if v in t]
        if pid == "G01":
            cost, nodes = val
        if pid == "G13":
            nodes = val

        if pid == "G06" and val is not None:
            cost = val
        if pid in ("G14", "G15"):
            nodes = args["path"]
        if pid in ("G08", "G11", "G16"):
            cost, edges = val
        if pid == "G09":
            edges = val
        if pid == "G07" and val:
            edges = [val]
        if pid == "G12":
            g = val
        if pid == "G15":
            g = after["residual"]
        if pid == "G16":
            g = edges
            edges = []
        if nodes:
            edges = list(zip(nodes, nodes[1:]))
        return dict(
            graph={
                str(k): (
                    {str(v): "" for v in d}
                    if isinstance(d, list)
                    else {str(v): "" if w is None else str(w) for v, w in d.items()}
                )
                for k, d in g.items()
            },
            left=left,
            right=right,
            removed=pid == "MST03",
            edges=[[str(e[0]), str(e[1])] for e in edges],
            cost=str(cost) if cost != None else "",
            start=str(args.get("start", args.get("source"))),
            end=str(args.get("end", args.get("sink"))),
        )
    except Exception:
        return {}


def preview(pid, args):
    e, a = bank.solve(pid, args)
    return dict(
        input=show(args),
        expected=repr(e)
        + ("\n" + show(a) if pid in ("G10", "G15", "D04", "D05", "D06") else ""),
        base=visual(
            pid if pid == "G10" or pid.startswith("B") else "G00", args, None, args
        ),
        ref=visual(pid, args, e, a),
    )


def diagnose(pid, c, r):
    args = c["args"]
    e, a = bank.solve(pid, args)
    x = preview(pid, args)
    x.update({k: v for k, v in c.items() if k != "args"})
    status = r["status"]
    msg = r.get("message", "")
    changes = []
    actual = "—"
    if status == "OK":
        v, b = unpack(r["value"]), unpack(r["after"])
        actual = repr(v) + (
            "\n" + show(b) if pid in ("G10", "G15", "D04", "D05", "D06") else ""
        )
        status, msg = bank.validate(pid, args, v, b, r["alias"])
        x["user"] = visual(pid, args, v, b)
        if status != "AC":
            changes = list(diff(a, b, "input"))[:40]
            if pid not in ("G01", "EH04", "EH05", "MF03"):
                changes += list(diff(e, v))[:40]
            if pid == "G05" and type(v) == list:
                x["matrix"] = [
                    [
                        [
                            str(w),
                            (
                                str(v[i][j])
                                if i < len(v) and type(v[i]) == list and j < len(v[i])
                                else "∅"
                            ),
                        ]
                        for j, w in enumerate(row)
                    ]
                    for i, row in enumerate(e)
                ]
            if pid == "G02" and type(v) == list:
                msg += f" Thiếu {[u for u in e if u not in v]}, thừa {[u for u in v if u not in e]}."
    cause = {
        "TLE": "Có thể vòng lặp thiếu điều kiện dừng.",
        "OLE": "Vượt giới hạn dữ liệu trả về hoặc ghi ra.",
        "MLE": "Kiểm tra kích thước cấu trúc dữ liệu.",
        "RE": "Xem dòng cuối traceback và kiểu tham số.",
        "IM": "Kiểm tra các thao tác ghi vào đối tượng đầu vào.",
    }.get(status, "")
    if status == "WA":
        cause = "Có thể cần kiểm tra " + (
            "kiểu trả về." if any("kiểu" in d[0] for d in changes) else c["purpose"]
        )
    tags = []
    g = next(iter(args.values()))
    if c["group"] == "Edge Cases":
        tags.append("Điều kiện biên")
    if isinstance(g, dict) and all(isinstance(row, dict) for row in g.values()):
        weights = [w for row in g.values() for w in row.values()]
        if 0 in weights and pid < "G12":
            tags.append("Cạnh trọng số 0")
        if any(w < 0 for w in weights):
            tags.append("Trọng số âm")
        if len(set(weights)) < len(weights) / (2 if "G07" <= pid <= "G11" else 1):
            tags.append("Trọng số bằng nhau")
    if "inf" in repr(e) or (pid == "G13" and not e):
        tags.append("Không tới được")
    if pid in ("G13", "G16"):
        tags.append("BFS")
    if pid in ("G12", "G15", "G16"):
        tags.append("Đồ thị dư")
    if status != "AC":
        if "kiểu" in str(changes) or "tuple" in msg or "list" in msg:
            tags.append("Kiểu trả về")
        if "thứ tự" in str(changes) + msg:
            tags.append("Thứ tự")
        if status in ("IM", "TLE", "RE"):
            tags.append(
                {"IM": "Thay đổi input", "TLE": "Quá thời gian", "RE": "Ngoại lệ"}[
                    status
                ]
            )
        if status == "WA":
            hints = {
                "Không tới được": "giá trị khi không có đường đi",
                "Cạnh trọng số 0": "điều kiện có bỏ qua trọng số 0 hay không",
                "Trọng số âm": "cách so sánh trọng số âm",
                "Trọng số bằng nhau": "quy tắc ưu tiên khi hòa",
                "BFS": "thứ tự duyệt BFS",
                "Đồ thị dư": "cập nhật cả hai chiều của cạnh",
                "Thứ tự": "thứ tự các phần tử",
                "Kiểu trả về": "kiểu dữ liệu yêu cầu",
            }
            for tag in reversed(tags):
                if tag in hints:
                    cause = (
                        "Hãy kiểm tra "
                        + hints[tag]
                        + ". Đây là giả thuyết dựa trên testcase."
                    )
                    break
    if status == "WA" and pid in bank.providers:
        cause = {
            "EH01": "Có thể bạn đã đếm hai chiều của cùng một cạnh hoặc giới hạn số lần đi qua một đỉnh.",
            "EH02": "Có thể bạn đã đếm số phần tử mà chưa kiểm tra từng đỉnh và từng cạnh.",
            "EH03": "Có thể thiếu bước kiểm tra cạnh cuối về đỉnh xuất phát.",
            "EH04": "Có thể còn một chu trình con chưa ghép hoặc điểm đầu không phù hợp.",
            "EH05": "Có thể nhánh đầu tiên bị bế tắc và chương trình chưa thử các nhánh khác.",
            "MST01": "Đếm đủ cạnh vẫn có thể bỏ sót một thành phần liên thông.",
            "MST02": "Kiểm tra tính hợp lệ trước khi so tổng trọng số. Hai cây tối ưu có thể khác nhau.",
            "MST03": "Có thể bạn đang tính trọng số của một phần cây. Hãy kiểm tra liên thông sau khi xóa cả hai chiều.",
            "MF01": "Có thể bạn đã đi qua cạnh có sức chứa bằng 0 hoặc quên thêm nguồn.",
            "MF02": "Kiểm tra xem có cộng nhầm các cạnh đi ngược từ T sang S hay không.",
            "MF03": "Có thể bạn đang cộng sức chứa trên đồ thị dư. Hãy tính lại trên graph ban đầu.",
        }.get(pid, bank.problems[pid]["hints"][0])
    if status == "IT":
        cause = (
            "Kiểm tra kiểu dữ liệu sau return ở mỗi nhánh, kể cả trường hợp đặc biệt."
        )
    if c["group"] == "Hidden":
        return dict(
            hidden=True,
            group="Hidden",
            name="Kiểm thử ẩn",
            status=status,
            ms=r["ms"],
            kb=r["kb"],
            tags=[],
            cause="",
        )
    return dict(
        x,
        tags=tags,
        status=status,
        actual=actual,
        message=msg,
        cause=cause,
        changes=changes,
        line=r.get("line"),
        ms=r["ms"],
        kb=r["kb"],
    )


def grade(pid, code, cases, progress, imports=False):
    t = bank.problems[pid]["template"]
    err = inspect_code(code, t, imports)
    if not err and pid == "B05":
        tree = ast.parse(code)
        names = {
            n.names[0].asname or "deque"
            for n in ast.walk(tree)
            if isinstance(n, ast.ImportFrom)
        }
        if not any(
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Name)
            and n.func.id in names
            for n in ast.walk(tree)
        ):
            err = ("RV", "B05 yêu cầu tạo hàng đợi bằng deque từ collections.", 1)
    if err:
        return dict(
            status=err[0],
            message=err[1],
            line=err[2],
            score=0,
            passed=0,
            failed=len(cases),
            ms=0,
            results=[],
            groups={},
        )
    name = ast.parse(t).body[0].name
    results = []
    groups = {}
    passed = score = 0
    progress.update(total=len(cases), done=0, passed=0)
    for i, r in enumerate(
        run(code, name, [c["args"] for c in cases], bank.provided(pid))
    ):
        c = cases[i]
        g = c["group"]
        w = 1 if pid in bank.providers else WEIGHTS.get(g, 2)
        d = diagnose(pid, c, r)
        d["id"] = c.get("id", f"{pid}-{i+1:02}")
        results.append(d)
        stat = groups.setdefault(g, [0, 0, 0, 0])
        stat[1] += 1
        stat[3] += w
        if d["status"] == "AC":
            passed += 1
            score += w
            stat[0] += 1
            stat[2] += w
        progress.update(done=i + 1, passed=passed)
    return dict(
        status=next((d["status"] for d in results if d["status"] != "AC"), "AC"),
        score=score,
        passed=passed,
        failed=len(results) - passed,
        results=results,
        groups=groups,
        ms=round(sum(d["ms"] for d in results), 2),
        kb=max(d["kb"] for d in results),
    )


def shrink(pid, code, args, status, imports):
    if isinstance(next(iter(args.values())), list):
        for key, values in args.items():
            for i in reversed(range(min(5, len(values)))):
                smaller = {**args, key: args[key][:i] + args[key][i + 1 :]}
                try:
                    bank.check(pid, smaller)
                except ValueError:
                    continue
                c = dict(
                    args=smaller,
                    name="Thu nhỏ",
                    purpose="danh sách",
                    group="Custom",
                    seed=None,
                )
                if grade(pid, code, [c], {}, imports)["status"] == status:
                    args = smaller
        return show(args)
    for k in list(next(iter(args.values())))[:5]:
        key = next(iter(args))
        g = args[key]
        smaller = {
            **args,
            key: {
                u: (
                    {v: w for v, w in d.items() if v != k}
                    if isinstance(d, dict)
                    else [v for v in d if v != k] if isinstance(d, list) else d
                )
                for u, d in g.items()
                if u != k
            },
        }
        try:
            bank.check(pid, smaller)
        except Exception:
            continue
        c = dict(
            args=smaller,
            name="Thu nhỏ",
            purpose="điều kiện biên",
            group="Custom",
            seed=None,
        )
        if grade(pid, code, [c], {}, imports)["status"] == status:
            args = smaller
    return show(args)
