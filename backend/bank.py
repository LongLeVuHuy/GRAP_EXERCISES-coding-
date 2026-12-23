import inspect, json
from copy import deepcopy
from pathlib import Path
from problems import reference
from problems.generator import make, special

root = Path(__file__).parent.parent / "problems"
problems = {}
funcs = {}
providers = {}


def generate(id, seed, **options):
    if id in providers:
        return providers[id].generate(id, seed, **options)
    return make(id, seed, **options)


def check(id, args):
    if id in providers:
        return providers[id].check(id, args)

    def require(cond, msg="Dữ liệu không đúng ràng buộc của bài."):
        if not cond:
            raise ValueError(msg)

    k = int(id[1:])
    keys = list(inspect.signature(funcs[id]).parameters)
    require(set(args) == set(keys), "Tham số cần có: " + ", ".join(keys))
    g = args[keys[0]]
    require(type(g) == dict and 1 <= len(g) <= 10, "Cần dictionary từ 1 đến 10 đỉnh.")
    typ = type(next(iter(g)))
    require(
        typ in (str, int) and all(type(x) == typ for x in g),
        "Nhãn phải cùng kiểu int hoặc str.",
    )

    def vertex(v):
        return type(v) == typ and v in g

    for key in ("u", "v", "start", "end", "via", "source", "sink"):
        if key in args:
            require(vertex(args[key]), key + " phải là đỉnh của đồ thị.")
    if k == 10:
        require(all(type(v) in (int, str) for v in g.values()))
        return
    for u, row in g.items():
        require(type(row) == dict)
        for v, w in row.items():
            require(vertex(v) and u != v, "Thiếu đỉnh hoặc có khuyên.")
            require(
                type(w) == int and (7 <= k <= 11 or w >= 0),
                "Trọng số phải nguyên và chỉ MST được dùng số âm.",
            )
    if 7 <= k <= 11:
        require(
            all(g[v].get(u) == w for u in g for v, w in g[u].items()),
            "Cần hai chiều bằng trọng số.",
        )
    if k in (13, 16):
        require(args["source"] != args["sink"], "Nguồn và đích phải khác nhau.")
    if k == 2:
        require(type(args["limit"]) == int and args["limit"] >= 0)
    if k in (3, 7):
        vs = args["visited" if k == 7 else "destinations"]
        require(type(vs) == (set if k == 7 else list) and all(map(vertex, vs)))
    if k in (14, 15):
        path = args["path"]
        require(
            type(path) == list
            and len(path) >= 2
            and all(map(vertex, path))
            and len(path) == len(set(path))
        )
        require(
            all(
                g[u].get(v, 0) > 0 and (k == 14 or u in g[v])
                for u, v in zip(path, path[1:])
            ),
            "Cần cạnh dương dọc path và cạnh ngược cho G15.",
        )
        if k == 15:
            require(
                type(args["delta"]) == int
                and 0 < args["delta"] <= reference.find_bottleneck(g, path)
            )


def solve(id, args):
    a = deepcopy(args)
    return funcs[id](**a), a


def solution(id):
    if id in providers:
        return providers[id].solution(id)
    f = funcs[id]
    helpers = [
        getattr(reference, name)
        for name in f.__code__.co_names
        if hasattr(reference, name)
    ]
    return "\n\n".join(map(inspect.getsource, helpers + [f]))


def diff(a, b, pos=""):
    if type(a) != type(b):
        return f"{pos} cần {type(a).__name__}, nhận {type(b).__name__}"
    if type(a) == dict:
        keys = {(type(x), x) for x in a}
        other = {(type(x), x) for x in b}
        if keys - other:
            return f"{pos} thiếu khóa {next(iter(keys-other))[1]!r}"
        if other - keys:
            return f"{pos} thừa khóa {next(iter(other-keys))[1]!r}"
        for x in a:
            d = diff(a[x], b[x], pos + f"[{x!r}]")
            if d:
                return d
    elif type(a) in (list, tuple):
        for i, (x, y) in enumerate(zip(a, b)):
            d = diff(x, y, pos + f"[{i}]")
            if d:
                if any(not diff(x, z) for z in b[i + 1 :]):
                    return d + " • kiểm tra thứ tự."
                return d
        if len(a) != len(b):
            return pos + (
                " thiếu " + repr(a[len(b)])
                if len(a) > len(b)
                else " thừa " + repr(b[len(a)])
            )
    elif type(a) == set:
        if {(type(x), x) for x in a} != {(type(x), x) for x in b}:
            return pos + " khác tập ban đầu."
    elif a != b:
        return f"{pos} cần {a!r}, nhận {b!r}"
    return ""


def validate(id, args, actual, after_args, alias=False):
    v, t = solve(id, args)
    if providers.get(id) in (foundations, basics):
        if id == "B07" and alias:
            return "WA", "Các hàng của ma trận phải độc lập."
        mutable = foundations.updates.get(id, [])
        for k in args:
            if k not in mutable and (d := diff(args[k], after_args[k], k)):
                return "IM", d
        if d := diff(t, after_args, "input"):
            return "WA", "Kiểm tra cập nhật tại chỗ. " + d
        if type(v) is not type(actual):
            return "IT", f"Cần {type(v).__name__}, nhận {type(actual).__name__}"
        d = diff(v, actual, "output")
        return ("WA", d) if d else ("AC", "")
    d = diff(t, after_args, "input")
    if d:
        if id in ("G10", "G15"):
            return "WA", "Kiểm tra cập nhật tại chỗ. " + d
        return "IM", d
    if id in providers:
        return providers[id].validate(id, args, actual)
    if id == "G12" and alias:
        return "WA", "Đồ thị dư còn dùng chung dictionary con với đầu vào."
    if id == "G01" and v[1]:
        if type(actual) != tuple or len(actual) != 2:
            return "WA", "Cần tuple (cost, path)."
        c, path = actual
        if type(c) != int or type(path) != list:
            return "WA", "Cần chi phí int và đường đi list."
        g = args["graph"]
        if (
            not path
            or any(type(x) != type(args["start"]) or x not in g for x in path)
            or path[0] != args["start"]
            or path[-1] != args["end"]
        ):
            return "WA", "Sai đỉnh đầu, cuối hoặc nhãn đỉnh."
        if args["start"] == args["end"] and len(path) != 1:
            return "WA", "Chỉ trả về đỉnh xuất phát trong path."
        cost = 0
        for x, y in zip(path, path[1:]):
            if y not in g[x]:
                return "WA", f"Không có cạnh {x!r} → {y!r}."
            cost += g[x][y]
        if c != cost or c != v[0]:
            return "WA", f"Chi phí đường đi là {cost}, khai báo {c}, tối ưu {v[0]}."
        return "AC", ""
    d = diff(v, actual, "output")
    return ("WA", d) if d else ("AC", "")


def cases(id):
    if id in providers:
        return providers[id].cases(id)
    out = []
    used = set()
    for i, group in enumerate(
        ["Basic"] * 10
        + ["Normal"] * 10
        + ["Edge Cases"] * 15
        + ["Random"] * 10
        + ["Challenge"] * 5
    ):
        j = i if i < 10 or i >= 35 else i + 15 if i < 20 else i - 10
        seed = int(id[1:]) * 1000 + j
        while True:
            a = make(id, seed, j)
            if repr(a) not in used:
                break
            seed += 51
        used.add(repr(a))
        g = next(iter(a.values()))
        name = f"{len(g)} đỉnh"
        if id == "G10":
            name += f" • {len(set(g.values()))} thành phần"
        elif id in ("G14", "G15"):
            name += f" • đường {len(a['path'])-1} cạnh, nút thắt {reference.find_bottleneck(g,a['path'])}"
        elif 10 <= j < 25:
            name = special[j - 10][2] if j != 10 or len(g) == 1 else "Hai đỉnh rời"
        else:
            name += f" • {sum(map(len,g.values()))//(2 if id in ('G07','G08','G09','G11') else 1)} cạnh"
        if 10 <= j < 25 and id not in ("G10", "G14", "G15"):
            if id in ("G07", "G08", "G09", "G11"):
                name = {
                    11: "Đỉnh cô lập",
                    16: (
                        "Hòa trọng số, ưu tiên u trước v"
                        if id in ("G07", "G08")
                        else name
                    ),
                    12: "Một cạnh và một đỉnh rời",
                    13: "Đường thẳng trọng số âm",
                    15: "Đường chi phí 0",
                    17: "Chu trình trọng số âm",
                    19: "Đỉnh rời và cạnh âm",
                    21: "Nhiều cây đồng trọng số",
                }.get(j, name)
            elif id != "G16" and j == 21:
                name = "Nhiều nhánh đồng trọng số"
            if id == "G01" and j == 22:
                name = "Nguồn trùng đích"
            if id == "G02" and j in (14, 15, 16, 18):
                name += " • bằng ngưỡng"
            if id == "G03" and j == 17:
                name = "Danh sách đích rỗng"
            if id == "G06" and j in (14, 16):
                name = "via trùng " + ("nguồn" if j == 14 else "đích")
            if id == "G07" and j in (14, 15):
                name = "visited " + ("rỗng" if j == 14 else "chứa mọi đỉnh")
        out.append(
            dict(
                id=f"{id}-{i+1:02}",
                name=name,
                group=group,
                seed=seed,
                purpose=name + ". " + problems[id]["hints"][0],
                args=a,
            )
        )
    return out


for file in sorted(root.glob("g*/metadata.json")):
    item = json.loads(file.read_text("utf8"))
    p = item["id"]
    problems[p] = item
    f = funcs[p] = getattr(reference, item["function"])
    item["template"] = f"def {f.__name__}{inspect.signature(f)}:\n    pass\n"
    item["examples"] = []
    for case, exp in zip(cases(p)[:3], item.pop("notes")):
        a = case["args"]
        v, t = solve(p, a)
        expected = repr(v)
        if p in ("G10", "G15"):
            expected += "\n" + next(iter(t)) + " = " + repr(next(iter(t.values())))
        item["examples"].append(
            dict(
                input="\n".join(f"{x} = {y!r}" for x, y in a.items()),
                expected=expected,
                explanation=exp,
            )
        )

from problems import eh, advanced, foundations, basics

for provider in (eh, advanced, foundations, basics):
    for pid, item in provider.problems.items():
        if pid in problems:
            raise ValueError(f"Trùng mã {pid}")
        problems[pid] = item
        providers[pid] = provider
        funcs[pid] = provider.funcs[pid]


practice = [p for p in problems if not p.startswith("X")]


def provided(pid):
    if providers.get(pid) is foundations:
        return foundations.provided(pid)
    if pid not in ("MF03", "MST02", "MST03"):
        return ""
    return "\n\n".join(inspect.getsource(fn) for fn in advanced.helpers(pid))
