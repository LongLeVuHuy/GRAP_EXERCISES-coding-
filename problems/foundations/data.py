from random import Random
from inspect import signature
from .solvers import funcs

INF = float("inf")
GROUPS = (
    ["Sample"] * 3
    + ["Basic"] * 12
    + ["Edge Cases"] * 20
    + ["Hidden"] * 20
    + ["Random"] * 25
    + ["Regression"] * 10
    + ["Stress"] * 10
)


def unweighted(pid):
    return pid.startswith(("T", "X3"))


def check(pid, a):
    def require(ok):
        if not ok:
            raise ValueError(
                "Kiểm tra kiểu nhãn, các đỉnh, cạnh và trạng thái theo ràng buộc của đề."
            )

    def number(x):
        return type(x) == int and x >= 0

    g = next(iter(a.values()))
    require(type(g) == dict)
    if pid == "D03" and not g:
        require(a["visited"] == set())
        return
    require(bool(g))
    kind = type(next(iter(g)))
    require(kind in (str, int) and all(type(u) == kind for u in g))

    def vertex(u):
        return type(u) == kind and u in g

    if "graph" in a:
        if not unweighted(pid):
            require(len(g) <= 10)
        for u, row in g.items():
            require(type(row) == (list if unweighted(pid) else dict))
            require(
                all(vertex(v) and v != u for v in row) and len(set(row)) == len(row)
            )
            for v in row:
                if unweighted(pid):
                    require(type(g[v]) == list and u in g[v])
                else:
                    require(number(row[v]))
                    if pid.startswith("X4"):
                        require(type(g[v]) == dict and g[v].get(u) == row[v])
    for k in ("start", "end", "u", "v", "source", "sink"):
        if k in a:
            require(vertex(a[k]))
    for k in ("weight", "limit"):
        if k in a:
            require(number(a[k]))
    if "weight" in a:
        require(a["u"] != a["v"])
    if "sink" in a:
        require(a["source"] != a["sink"])
    if "path" in a:
        require(type(a["path"]) == list and all(type(x) == kind for x in a["path"]))
    if "visited" in a:
        require(type(a["visited"]) == set and all(map(vertex, a["visited"])))
    for k in ("distance", "parent"):
        if k not in a:
            continue
        d = a[k]
        require(type(d) == dict and len(d) == len(g) and all(map(vertex, d)))
        for x in d.values():
            require(
                (number(x) or x == INF) if k == "distance" else (x is None or vertex(x))
            )
    if pid == "D07":
        done = set()
        for u in g:
            chain = set()
            while u is not None and u not in done:
                require(u not in chain)
                chain.add(u)
                u = g[u]
            done.update(chain)


def generate(pid, seed, **opts):
    r = Random(seed)
    n = opts.get("n", r.randint(1, 10))
    if pid == "D04" or pid.startswith("X5"):
        n = max(2, n)
    letters = opts.get("strings", r.choice([True, False]))
    nodes = [chr(65 + i) if letters else i for i in range(n)]
    r.shuffle(nodes)
    start, end = nodes[0], nodes[-1]
    low = max(0, opts.get("low", 0))
    high = max(low, opts.get("high", 9))
    density = opts.get("density", r.random())
    plain = unweighted(pid)
    symmetric = plain or pid.startswith("X4") or not opts.get("directed", True)
    graph = {u: [] if plain else {} for u in nodes}

    def add(u, v):
        if plain:
            graph[u].append(v)
            graph[v].append(u)
        else:
            graph[u][v] = r.randint(low, high)
            if symmetric:
                graph[v][u] = graph[u][v]

    for i, u in enumerate(nodes):
        for j, v in enumerate(nodes):
            if i == j or symmetric and j < i:
                continue
            if (j == i + 1 and opts.get("connected", False)) or r.random() < density:
                add(u, v)
    distance = {u: r.choice([INF, 0, 2, r.randint(0, 20)]) for u in nodes}
    parent = {u: r.choice([None] + nodes[:i]) for i, u in enumerate(nodes)}
    visited = {u for u in nodes if r.random() < 0.4}
    path = r.choice(
        [
            [],
            [start],
            [start, "?" if letters else -1],
            nodes,
            nodes + nodes[:1],
            [start, end, start],
        ]
    )
    if seed % 4 == 0 and "path" in signature(funcs[pid]).parameters and not opts:
        graph = {u: [] if plain else {} for u in nodes}
        for u, v in zip(nodes, nodes[1:]):
            add(u, v)
        path = nodes
    args = dict(
        graph=graph,
        start=start,
        end=end,
        source=start,
        sink=end,
        limit=r.randint(low, high),
        distance=distance,
        parent=parent,
        visited=visited,
        u=start,
        v=end,
        path=path,
        weight=r.randint(low, high),
    )
    return {k: args[k] for k in signature(funcs[pid]).parameters}


def sample(pid):
    g = {"A": {"B": 4, "C": 1}, "B": {"D": 1}, "C": {"B": 2, "D": 5}, "D": {}}
    tree = {
        "A": ["C", "B"],
        "B": ["A", "E", "D"],
        "C": ["A", "F"],
        "D": ["B"],
        "E": ["B"],
        "F": ["C"],
    }
    euler = {"A": ["B", "C"], "B": ["A", "C"], "C": ["B", "A", "D"], "D": ["C"]}
    state = dict(
        graph=g, distance=dict(A=0, B=INF, C=INF, D=INF), parent=dict.fromkeys(g)
    )
    if pid.startswith("X4"):
        for u in g:
            for v, w in g[u].items():
                g[v][u] = w
    args = dict(graph=g, start="A", end="D", source="A", sink="D", limit=2)
    if pid.startswith("X3") or pid in ("T01", "T02"):
        return dict(graph=tree, start="A")
    if pid.startswith("X"):
        return {k: args[k] for k in signature(funcs[pid]).parameters}
    return {
        "T03": dict(
            graph={"A": ["B", "D"], "B": ["A", "C"], "C": ["B", "D"], "D": ["C", "A"]}
        ),
        "T04": dict(graph=euler),
        "T05": dict(graph=euler, path=list("CABCD")),
        "D01": dict(graph=g, path=list("ACBD")),
        "D02": dict(graph=g, start="A"),
        "D03": dict(distance=dict(A=0, B=5, C=2, D=INF), visited={"A"}),
        "D04": dict(
            distance=dict(A=3, B=10),
            parent=dict(A=None, B=None),
            u="A",
            v="B",
            weight=4,
        ),
        "D05": dict(**state, visited={"A"}, u="A"),
        "D06": dict(**state, visited=set()),
        "D07": dict(parent=dict(A=None, B="A", C="B", D="C"), start="A", end="D"),
        "D08": dict(graph=g, start="A"),
    }[pid]


def boundaries(pid):
    # Pin common mistakes independently of random generation.
    return {
        "T04": [
            dict(graph={0: [], 1: [2], 2: [1]}),
            dict(
                graph={0: [1, 2], 1: [0, 2], 2: [0, 1], 3: [4, 5], 4: [3, 5], 5: [3, 4]}
            ),
        ],
        "T05": [
            dict(graph={0: [1], 1: [0]}, path=[0, 1, 0]),
            dict(graph={0: []}, path=[0]),
        ],
        "D01": [
            dict(graph={0: {1: 0}, 1: {0: 2}}, path=[0, 1, 0]),
            dict(graph={0: {}}, path=[]),
        ],
        "D03": [
            dict(distance={2: 1, 0: 1, 1: 0}, visited={1}),
            dict(distance={}, visited=set()),
        ],
        "D04": [
            dict(distance={0: 2, 1: 5}, parent={0: None, 1: None}, u=0, v=1, weight=3),
            dict(
                distance={0: INF, 1: INF}, parent={0: None, 1: None}, u=0, v=1, weight=0
            ),
        ],
        "D05": [
            dict(
                graph={0: {1: 0}, 1: {}},
                distance={0: 0, 1: 8},
                parent={0: None, 1: None},
                visited={1},
                u=0,
            )
        ],
        "D06": [
            dict(
                graph={0: {}, 1: {}},
                distance={0: 0, 1: INF},
                parent={0: None, 1: None},
                visited={0},
            )
        ],
        "D07": [
            dict(parent={0: None, 1: 0, 2: 1}, start=1, end=2),
            dict(parent={0: None, 1: 0}, start=1, end=0),
        ],
        "D08": [dict(graph={3: {2: 1, 1: 1}, 1: {0: 0}, 2: {0: 0}, 0: {}}, start=3)],
    }.get(pid, [])


def cases(pid):
    out = []
    fixed = [sample(pid)] + boundaries(pid)
    used = set()
    for i, group in enumerate(GROUPS):
        seed = int.from_bytes(pid.encode(), "big") * 1000 + i
        opts = {}
        if group == "Stress":
            opts = dict(n=10, density=0.85)
        if group == "Edge Cases" or i in (1, 2):
            opts = dict(
                n=1 + i % 8,
                density=[0, 0.3, 1, 0.6][i % 4],
                high=i % 3,
                connected=i % 3 == 0,
            )
        while True:
            a = fixed[i] if i < len(fixed) else generate(pid, seed, **opts)
            if repr(a) not in used:
                break
            seed += 100
            opts = {}
        used.add(repr(a))
        g = next(iter(a.values()))
        name = f"{len(g)} đỉnh"
        if "graph" in a:
            name += f" · {sum(map(len,g.values()))//(2 if unweighted(pid) or pid.startswith('X4') else 1)} cạnh"
        if "visited" in a:
            name += f" · {len(a['visited'])} đã chốt"
        if "path" in a:
            name += f" · dãy dài {len(a['path'])}"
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
