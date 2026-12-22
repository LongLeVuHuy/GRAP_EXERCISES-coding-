from itertools import permutations
from collections import Counter


def check(pid, args):
    field = "path" if pid <= "EH03" else "start"
    if set(args) != {"graph", field}:
        raise ValueError("Cần graph và " + field)
    g = args["graph"]
    limit = {"EH04": 8, "EH05": 7}.get(pid, 10)
    if type(g) != dict or not 1 <= len(g) <= limit:
        raise ValueError(f"graph phải là dictionary có từ 1 đến {limit} đỉnh.")
    typ = type(next(iter(g)))
    if typ not in (int, str) or any(type(v) != typ for v in g):
        raise ValueError("Nhãn đỉnh phải cùng kiểu int hoặc str.")
    for u, vs in g.items():
        if type(vs) != list or any(type(v) != typ or v not in g for v in vs):
            raise ValueError(f"Danh sách kề của {u!r} không hợp lệ.")
        if u in vs or len(set(vs)) != len(vs):
            raise ValueError("Không cho phép cạnh khuyên hoặc cạnh lặp.")
    if any(u not in g[v] for u in g for v in g[u]):
        raise ValueError("Danh sách kề phải đối xứng.")
    if pid == "EH04" and sum(map(len, g.values())) > 24:
        raise ValueError("Đồ thị có nhiều hơn 12 cạnh.")
    if field == "path":
        p = args[field]
        if type(p) != list or any(type(u) not in (int, str) for u in p):
            raise ValueError("path phải là list các nhãn kiểu int hoặc str.")
    elif type(args[field]) != typ or args[field] not in g:
        raise ValueError("start phải thuộc graph.")


def euler_possible(g, s):
    odd = {u for u, vs in g.items() if len(vs) % 2}
    if odd and (len(odd) != 2 or s not in odd):
        return False
    seen = {s}
    q = [s]
    for u in q:
        for v in g[u]:
            if v not in seen:
                seen.add(v)
                q.append(v)
    return all(not g[u] or u in seen for u in g)


def hamilton_possible(g, s):
    if len(g) < 3:
        return False
    for order in permutations(v for v in g if v != s):
        if all(v in g[u] for u, v in zip((s,) + order, order + (s,))):
            return True
    return False


def violation(pid, g, p):
    if not p:
        return "Dãy đỉnh rỗng."
    for i, v in enumerate(p):
        if type(v) != type(next(iter(g))) or v not in g:
            return f"path[{i}] = {v!r} không thuộc đồ thị."
    if pid in ("EH03", "EH05") and len(g) < 3:
        return "Chu trình Hamilton cần ít nhất ba đỉnh."
    used = {}
    for i, (u, v) in enumerate(zip(p, p[1:])):
        if v not in g[u]:
            return f"Không có cạnh {u!r} → {v!r} ở bước {i+1}."
        if pid in ("EH01", "EH04"):
            edge = tuple(sorted((u, v)))
            if edge in used:
                a, b = used[edge]
                return f"{a!r} → {b!r} và {u!r} → {v!r} dùng cùng một cạnh vô hướng. Cạnh này bị lặp ở bước {i+1}."
            used[edge] = (u, v)
    if pid in ("EH01", "EH03", "EH05") and p[0] != p[-1]:
        return f"Dãy kết thúc ở {p[-1]!r} thay vì trở lại {p[0]!r}."
    if pid in ("EH01", "EH04"):
        for u in g:
            for v in g[u]:
                if tuple(sorted((u, v))) not in used:
                    return f"Chưa đi qua cạnh {u!r} – {v!r}."
    else:
        counts = Counter(p if pid == "EH02" else p[:-1])
        for u, n in counts.items():
            if n > 1:
                return f"Đỉnh {u!r} xuất hiện {n} lần, vượt quá một lần cho phép."
        for u in g:
            if u not in counts:
                return f"Dãy còn thiếu đỉnh {u!r}."
    return ""


def validate(pid, args, actual):
    g = args["graph"]
    if pid <= "EH03":
        if type(actual) != bool:
            return "IT", f"Cần trả về bool, đã nhận {type(actual).__name__}."
        error = violation(pid, g, args["path"])
        if actual == bool(error):
            return (
                "WA",
                error
                or {
                    "EH01": "Dãy khép kín và sử dụng mỗi cạnh đúng một lần. Đỉnh được phép xuất hiện lại.",
                    "EH02": "Dãy đi qua đủ các đỉnh, mỗi đỉnh đúng một lần, và các bước đều có cạnh nối. Không cần quay lại đầu.",
                    "EH03": "Dãy khép kín, mỗi đỉnh xuất hiện đúng một lần trước bước quay lại đầu. Mọi bước đều có cạnh nối.",
                }[pid],
            )
        return "AC", ""
    if type(actual) != list:
        return "IT", f"Cần trả về list, đã nhận {type(actual).__name__}."
    s = args["start"]
    if not actual:
        possible = (euler_possible if pid == "EH04" else hamilton_possible)(g, s)
        if not possible:
            return "AC", ""
        return (
            "WA",
            f"Có lời giải bắt đầu ở {s!r}. Chỉ trả [] khi không có cách đi hợp lệ.",
        )
    if type(actual[0]) != type(s) or actual[0] != s:
        return "WA", f"Đỉnh đầu phải là {s!r}, đã nhận {actual[0]!r}."
    error = violation(pid, g, actual)
    return ("WA", error) if error else ("AC", "")
