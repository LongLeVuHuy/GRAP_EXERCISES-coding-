import inspect
import json
from pathlib import Path
from . import reference
from .generator import cases, generate
from .validator import check, validate

problems = json.loads(Path(__file__).with_name("metadata.json").read_text("utf8"))
funcs = {}


def solution(pid):
    return inspect.getsource(funcs[pid])


for pid, meta in problems.items():
    f = funcs[pid] = getattr(reference, meta["function"])
    common = "graph là dictionary biểu diễn đồ thị đơn vô hướng. Mỗi đỉnh có một list đỉnh kề, kể cả list rỗng nếu đỉnh cô lập. Danh sách kề đối xứng, không khuyên hay cạnh lặp. Nhãn đỉnh cùng kiểu int hoặc str."
    field = (
        " path là list có thể rỗng hoặc chứa nhãn lạ."
        if pid <= "EH03"
        else " start thuộc đồ thị."
    )
    meta.update(
        id=pid,
        group="Euler & Hamilton",
        constraints=meta["constraints"] + " " + common + field,
        template=f"def {f.__name__}{inspect.signature(f)}:\n    pass\n",
        examples=[],
    )
    for case, why in zip(cases(pid), meta.pop("notes")):
        a = case["args"]
        meta["examples"].append(
            dict(
                input="\n".join(f"{k} = {v!r}" for k, v in a.items()),
                expected=repr(f(**a)),
                explanation=why,
            )
        )
