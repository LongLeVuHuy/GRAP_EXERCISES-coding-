from inspect import getsource, signature
from .solvers import funcs, helpers
from .generator import cases, generate, fixed
from .validators import validate, check
from .metadata import metadata


def solution(pid):
    return getsource(funcs[pid])


notes = {
    "MST01": [
        "AB và BC nối cả ba đỉnh, không tạo chu trình.",
        "AB và AC có tổng trọng số 9 nhưng vẫn là cây khung.",
        "BA và AB là hai cách ghi cùng một cạnh.",
    ],
    "MST02": [
        "Hai cạnh nhẹ nhất nối đủ ba đỉnh với tổng 3.",
        "Tổng 9 lớn hơn 3 của cây gồm AB và BC.",
        "Đảo hướng cạnh AB không làm thay đổi tổng 3.",
    ],
    "MST03": [
        "Bỏ AB thì cần cả AC và BC với tổng 7 + 1 = 8.",
        "Bỏ AC vẫn còn cây tối ưu AB và BC với tổng 3.",
        "Xóa cạnh duy nhất khiến A và B bị tách rời.",
    ],
    "MF01": [
        "Đi được từ A đến B, nhưng B → C có sức chứa dư 0.",
        "Nguồn luôn đến được chính nó.",
        "Cả A → B và B → C đều có sức chứa dư dương.",
    ],
    "MF02": [
        "Hai cạnh từ A ra ngoài có tổng sức chứa 2 + 1 = 3.",
        "Chỉ có B → A, ngược chiều cần tính.",
        "A và B cùng phía, nên chỉ tính B → C với sức chứa 1.",
    ],
    "MF03": [
        "Tách riêng A cho giá trị 3. Nếu đưa B sang phía A, giá trị tăng lên 5.",
        "Không có cạnh nào đi từ A sang B.",
        "Cắt cạnh B → C tốn 1, ít hơn cắt cạnh A → B.",
    ],
}
problems = {}
for pid, (title, difficulty, description, rules, complexity, hints) in metadata.items():
    fn = funcs[pid]
    minimum = 2 if pid in ("MST03", "MF02", "MF03") else 1
    examples = []
    for i, note in enumerate(notes[pid]):
        _, args = fixed(pid, i)
        examples.append(
            dict(
                input="\n".join(f"{k} = {v!r}" for k, v in args.items()),
                expected=repr(fn(**args)),
                explanation=note,
            )
        )
    problems[pid] = dict(
        id=pid,
        title=title,
        difficulty=difficulty,
        description=description,
        complexity=complexity,
        hints=hints,
        group=(
            "Minimum Spanning Tree"
            if pid.startswith("MST")
            else "Maximum Flow & Minimum Cut"
        ),
        function=fn.__name__,
        constraints=f"{minimum}–10 đỉnh cùng kiểu int hoặc str. Dictionary lồng nhau có đủ khóa cho mọi đỉnh, không khuyên hay cạnh lặp. "
        + rules,
        helper_names=[f.__name__ + str(signature(f)) for f in helpers(pid)],
        template=f"def {fn.__name__}{signature(fn)}:\n    pass\n",
        examples=examples,
    )
