from random import Random
from ..foundations.data import GROUPS, check as graph_check, generate as graph_generate

pairs = [("A", "B"), ("A", "C"), ("B", "C")]
examples = {
    "B01": [
        dict(vertices=list("ABACB")),
        dict(vertices=[3, 1, 3, 2, 1]),
        dict(vertices=[]),
    ],
    "B02": [
        dict(A=[1, 2, 3], B=[2, 3, 4]),
        dict(A=[5, 3, 1, 3], B=[4, 3, 5, 5]),
        dict(A=[], B=[]),
    ],
    "B03": [
        dict(vertices=list("ABACBA")),
        dict(vertices=[1, 2, 2, 3, 3, 3]),
        dict(vertices=[]),
    ],
    "B04": [
        dict(edges=[("A", "B", 5), ("A", "C", 2), ("B", "C", 2), ("C", "D", 1)]),
        dict(edges=[(2, 3, 5), (1, 4, 5), (1, 2, 5), (3, 4, 5)]),
        dict(edges=[]),
    ],
    "B05": [
        dict(
            operations=[
                ("push", "A"),
                ("push", "B"),
                ("push", "C"),
                ("pop",),
                ("push", "D"),
                ("pop",),
                ("pop",),
            ]
        ),
        dict(
            operations=[
                ("pop",),
                ("push", 10),
                ("push", 20),
                ("pop",),
                ("pop",),
                ("pop",),
            ]
        ),
        dict(operations=[]),
    ],
    "B06": [
        dict(vertices=list("ABCD"), edges=pairs),
        dict(vertices=[1, 2, 3, 4, 5], edges=[(1, 4), (3, 2), (5, 1), (1, 2), (4, 3)]),
        dict(vertices=[], edges=[]),
    ],
    "B07": [
        dict(vertices=list("ABCD"), edges=pairs),
        dict(vertices=list("CADB"), edges=[("A", "B"), ("A", "C"), ("B", "D")]),
        dict(vertices=[], edges=[]),
    ],
}
for pid in ["XM1", "XM2"]:
    examples[pid] = [
        dict(graph={1: {2: 1, 3: 3}, 2: {1: 1, 3: 2}, 3: {1: 3, 2: 2}}, limit=2),
        dict(graph={1: {2: 3}, 2: {1: 3}}, limit=1 if pid == "XM1" else 3),
        dict(graph={1: {}}, limit=0),
    ]
for pid in ["XP1", "XP2"]:
    examples[pid] = [
        dict(graph={1: [2, 3], 2: [1, 3], 3: [1, 2]}, path=[1, 2, 3, 1]),
        dict(graph={1: [2], 2: [1, 3], 3: [2]}, path=[1, 2, 3]),
        dict(graph={1: []}, path=[1]),
    ]


def check(pid, a):
    def require(ok):
        if not ok:
            raise ValueError(
                "Kiểm tra kiểu dữ liệu, nhãn đỉnh và cấu trúc từng phần tử theo đề."
            )

    if pid.startswith("X"):
        return graph_check("X4F" if pid.startswith("XM") else "T05", a)
    require(all(type(v) == list for v in a.values()))
    vs = a.get("vertices", [])
    require(all(type(x) in (int, str) for x in vs))
    if pid == "B02":
        require(all(type(x) == int for x in a["A"] + a["B"]))
    if pid == "B05":
        for op in a["operations"]:
            require(
                type(op) == tuple
                and (op == ("pop",) or len(op) == 2 and op[0] == "push")
            )
    if pid == "B04":
        labels = set()
        for edge in a["edges"]:
            require(type(edge) == tuple and len(edge) == 3 and type(edge[2]) == int)
            labels.update(map(type, edge[:2]))
        require(len(labels) <= 1 and labels <= {int, str})
    if pid in ("B06", "B07"):
        require(len(set(map(type, vs))) <= 1 and len(set(vs)) == len(vs))
        used = set()
        for e in a["edges"]:
            require(
                type(e) == tuple
                and len(e) == 2
                and all(type(v) in (int, str) and v in vs for v in e)
            )
            pair = frozenset(e)
            require(len(pair) == 2 and pair not in used)
            used.add(pair)
        if pid == "B07" and len(vs) > 120:
            raise ValueError("Ma trận quá lớn cho giới hạn đầu ra.")


def generate(pid, seed, **opts):
    rng = Random(seed)
    if pid.startswith("XM"):
        a = graph_generate("X4F", seed, **opts)
        return dict(graph=a["graph"], limit=a["limit"])
    if pid.startswith("XP"):
        a = graph_generate("T05", seed, **opts)
        nodes = list(a["graph"])
        if not opts and seed % 4 in (0, 1) and len(nodes) > 2:
            path = nodes + [nodes[0]] if pid == "XP2" or seed % 4 == 1 else nodes
            g = {x: [] for x in nodes}
            for u, v in zip(path, path[1:]):
                g[u].append(v)
                g[v].append(u)
            return dict(graph=g, path=path)
        return a
    n = opts.get("n", rng.randint(2, 10))
    strings = opts.get("strings", rng.choice([True, False]))
    nodes = rng.sample(list("ABCDEFGHIJKLMNO") if strings else list(range(-5, 15)), n)
    if pid in ("B01", "B03"):
        return dict(vertices=rng.choices(nodes, k=rng.randint(1, 3 * n)))
    if pid == "B02":

        def seq():
            return [rng.randint(-n, n) for _ in range(rng.randint(0, n * 2))]

        return dict(A=seq(), B=seq())
    if pid == "B04":
        return dict(
            edges=[
                (
                    rng.choice(nodes),
                    rng.choice(nodes),
                    rng.randint(opts.get("low", -3), opts.get("high", 3)),
                )
                for _ in range(n * 2)
            ]
        )
    if pid == "B05":
        return dict(
            operations=[
                ("pop",) if rng.random() < 0.5 else ("push", rng.choice(nodes))
                for _ in range(n * 2)
            ]
        )
    edges = []
    for i, u in enumerate(nodes):
        for j, v in enumerate(nodes[i + 1 :], i + 1):
            if (opts.get("connected") and j == i + 1) or rng.random() < opts.get(
                "density", 0.4
            ):
                edges.append(rng.choice([(u, v), (v, u)]))
    rng.shuffle(edges)
    return dict(vertices=nodes, edges=edges)


def cases(pid):
    out = []
    used = set()
    for i, group in enumerate(GROUPS):
        seed = int.from_bytes(pid.encode(), "big") * 1000 + i
        opts = dict(n=10, density=0.85) if group == "Stress" else {}
        if group == "Edge Cases":
            opts = dict(n=1 + i % 5, density=i % 2, high=1)
        a = examples[pid][i] if i < 3 else generate(pid, seed, **opts)
        while repr(a) in used:
            seed += 101
            a = generate(pid, seed)
        used.add(repr(a))
        name = " · ".join(
            f"{k} có {len(v)} phần tử"
            for k, v in a.items()
            if isinstance(v, (dict, list))
        )
        out.append(
            dict(
                id=f"{pid}-{i+1:03}",
                group=group,
                args=a,
                seed=seed,
                name=name,
                purpose=name,
            )
        )
    return out
