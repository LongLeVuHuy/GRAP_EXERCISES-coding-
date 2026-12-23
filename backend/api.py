import random, time, threading, subprocess, traceback, datetime
from concurrent.futures import ThreadPoolExecutor
from typing import Literal
import black
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel, Field
from . import db, bank, judge, exams
from .db import get, rows, save, uid

app = FastAPI(title="GraphJudge")
app.add_middleware(
    TrustedHostMiddleware, allowed_hosts=["127.0.0.1", "localhost", "testserver"]
)
jobs = {}
pool = ThreadPoolExecutor(2)
suites = {k: bank.cases(k) for k in bank.problems}
with db.engine.begin() as conn:
    for k, v in bank.problems.items():
        save("problems", k, v, conn)
        save(
            "test_cases",
            k,
            [dict(c, args=judge.show(c["args"])) for c in suites[k]],
            conn,
        )


def active():
    return next((e for e in rows("exams").values() if e["state"] != "finished"), None)


@app.middleware("http")
async def local(req: Request, next):
    origin = req.headers.get("origin")
    if origin and origin != "http://" + req.headers["host"]:
        return JSONResponse({"detail": "Origin"}, 403)
    path = req.url.path
    if path.startswith("/api/") and (e := active()):
        ok = (
            path
            in [
                "/api/problems",
                "/api/health",
                "/api/format",
                "/api/exams/" + e["id"],
                "/api/exams/" + e["id"] + "/finish",
            ]
            or path.startswith(("/api/jobs/", "/api/drafts/", "/api/sessions/"))
            or any(
                path in (f"/api/problems/{p}", f"/api/problems/{p}/run")
                for p in e["ids"]
            )
        )
        if not ok:
            return JSONResponse({"detail": "Đang thi"}, 403)
    try:
        return await next(req)
    except (
        ValueError,
        TypeError,
        SyntaxError,
        KeyError,
        AssertionError,
        IndexError,
        RecursionError,
    ) as err:
        return JSONResponse({"detail": str(err)}, 422)


def public(p):
    if p not in bank.problems:
        raise HTTPException(404, "Bài không tồn tại")
    b = bank.problems[p].copy()
    b["limits"] = (
        f"{judge.TIME:g} giây / test · {judge.MEM} MB · {judge.SIZE//1024} KB đầu ra"
    )
    b["edges"] = list(
        dict.fromkeys(c["name"] for c in suites[p] if c["group"] == "Edge Cases")
    )
    if active():
        b.pop("hints", None)
        b.pop("edges", None)
    return b


@app.get("/api/health")
def health():
    try:
        ready = (
            subprocess.run(
                ["docker", "image", "inspect", "graphjudge:2"],
                timeout=4,
                capture_output=True,
            ).returncode
            == 0
        )
    except Exception:
        ready = False
    return dict(docker=ready, exam=active())


@app.get("/api/problems")
def listing():
    e = active()
    return [public(p) for p in (e["ids"] if e else bank.practice)]


@app.get("/api/problems/{p}")
def problem(p: str):
    return public(p)


@app.post("/api/problems/{p}/solution")
def solution(p: str):
    return bank.solution(p)


class Code(BaseModel):
    code: str = Field(max_length=65536)


@app.post("/api/format")
def fmt(b: Code):
    try:
        return black.format_str(b.code, mode=black.Mode())
    except black.InvalidInput as exc:
        raise HTTPException(422, str(exc))


def draftkey(p):
    e = active()
    return (e["id"] if e else "") + p


@app.get("/api/drafts/{p}")
def draft(p: str):
    return get("user_drafts", draftkey(p), {"code": public(p)["template"]})


@app.put("/api/drafts/{p}")
def write(p: str, b: Code, scope: str = "practice"):
    if scope != (active() or {}).get("id", "practice"):
        raise HTTPException(409, "Phiên đã thay đổi, hãy tải lại trang")
    if (e := active()) and time.time() >= e["end"]:
        raise HTTPException(403, "Hết giờ")
    return save(
        "user_drafts", ("" if scope == "practice" else scope) + p, b.model_dump()
    )


@app.post("/api/sessions/{p}")
def tick(p: str, seconds: int = 5):
    with db.lock:
        k = draftkey(p) + ":" + str(datetime.date.today())
        save(
            "practice_sessions",
            k,
            get("practice_sessions", k, 0) + min(10, max(0, seconds)),
        )


@app.put("/api/options/{p}")
def options(p: str, b: dict):
    save("bookmarks", p, bool(b.get("star")))
    return save("settings", p, b)


@app.get("/api/backup")
def backup():
    return db.backup()


@app.post("/api/restore")
def restore(b: dict):
    db.restore(b)


@app.get("/api/submissions")
def history():
    return sorted(rows("submissions").values(), key=lambda s: -s["time"])


@app.get("/api/submissions/{k}")
def sub(k: str):
    return get("submissions", k)


@app.get("/api/submissions/{k}/results")
def results(k: str):
    return get("submission_results", k)


@app.get("/api/statistics")
@app.get("/api/dashboard")
def dashboard():
    h = [r for r in history() if r["mode"] == "submit"]
    return dict(
        history=h,
        examPlan=exams.plan,
        review=[
            public(p) for p in sorted({s["pid"] for s in h if s["pid"].startswith("X")})
        ],
        stress=[s for s in history() if s["mode"] == "stress-test"],
        options=rows("settings"),
        sessions=rows("practice_sessions"),
        custom=list(rows("custom_test_cases").values()),
        exams=list(rows("exams").values()),
    )


class Options(BaseModel):
    n: int = Field(ge=1, le=10)
    density: float = Field(ge=0, le=1)
    low: int
    high: int
    directed: bool
    connected: bool
    strings: bool


class Attempt(Code):
    input: str = ""
    count: Literal[100, 500, 1000] = 100
    seed: int | None = None
    options: Options | None = None


@app.post("/api/problems/{p}/playback")
def learner_steps(p: str, b: Attempt):
    from .playback import playback

    if p not in bank.problems:
        raise HTTPException(404)
    try:
        return playback(p, b.code, b.input)
    except (OSError, RuntimeError, StopIteration) as exc:
        raise HTTPException(
            503,
            "Không chạy được mô phỏng. Kiểm tra Docker Desktop và chạy lại start.bat.",
        ) from exc


@app.post("/api/problems/{p}/trace")
def trace_steps(p: str, b: Attempt):
    from problems.trace import trace

    if p not in bank.problems:
        raise HTTPException(404)
    return trace(p, judge.parse(p, b.input))


@app.post("/api/problems/{p}/preview")
@app.post("/api/problems/{p}/save")
@app.post("/api/problems/{p}/random")
@app.post("/api/problems/{p}/edge")
def custom(req: Request, p: str, b: Attempt):
    action = req.url.path.split("/")[-1]
    if action == "random":
        opts = b.options.model_dump() if b.options else {}
        if opts and (
            opts["low"] > opts["high"]
            or (p in ("G13", "G14", "G15", "G16") and opts["n"] < 2)
            or p in ("G14", "G15")
            and (opts["high"] < 1 or opts["n"] == 2 and not opts["connected"])
        ):
            raise ValueError("Cấu hình không tạo được đồ thị hợp lệ")
        a = bank.generate(
            p, b.seed if b.seed != None else random.randrange(2**31), **opts
        )
    elif action == "edge":
        a = random.choice([c for c in suites[p] if c["group"] == "Edge Cases"])["args"]
    else:
        a = judge.parse(p, b.input)
    bank.check(p, a)
    if action == "save":
        save("custom_test_cases", uid(), dict(pid=p, input=b.input))
    return judge.preview(p, a)


def execute(p, code, mode, cases, state, exam=""):
    imports = False
    r = judge.grade(p, code, cases, state, imports)
    if mode == "stress-test" and r["failed"] and r["results"]:
        j = next(i for i, d in enumerate(r["results"]) if d["status"] != "AC")
        r["results"][j]["small"] = judge.shrink(
            p, code, cases[j]["args"], r["status"], imports
        )
    if mode in ("submit", "stress-test"):
        k = uid()
        details = r.pop("results")
        r.update(
            id=k,
            pid=p,
            code=code,
            mode=mode,
            time=time.time(),
            exam=exam,
            version="1.1" if p.startswith("G") else "2.0",
            seeds=[None if c["group"] == "Hidden" else c["seed"] for c in cases],
            analytics=[dict(tags=d["tags"], ok=d["status"] == "AC") for d in details],
            errors=[
                dict(name=d["name"], status=d["status"], cause=d["cause"])
                for d in details
                if d["status"] != "AC"
            ],
        )
        with db.lock, db.engine.begin() as conn:
            save("submissions", k, r, conn)
            save("submission_results", k, details, conn)
        r["results"] = details
    return r


def work(k, *args):
    try:
        r = execute(*args, jobs[k], jobs[k]["exam"])
        if jobs[k]["exam"]:
            for d in r["results"]:
                for key in ["cause", "purpose", "tags", "ref", "user", "base"]:
                    d.pop(key, None)
        jobs[k]["result"] = r
    except Exception:
        traceback.print_exc()
        jobs[k]["result"] = dict(
            status="JE",
            message="Judge Error · Kiểm tra Docker Desktop và chạy setup.bat nếu thiếu image. Hãy thử lại.",
        )


@app.post("/api/problems/{p}/run")
@app.post("/api/problems/{p}/submit")
@app.post("/api/problems/{p}/custom-test")
@app.post("/api/problems/{p}/stress-test")
def attempt(req: Request, p: str, b: Attempt):
    public(p)
    mode = req.url.path.split("/")[-1]
    cases = suites[p]
    if mode == "run":
        cases = cases[:3]
    if mode == "custom-test":
        cases = [
            dict(
                args=judge.parse(p, b.input),
                group="Custom",
                name="Tự tạo",
                purpose="điều kiện của đề",
                seed=None,
            )
        ]
    if mode == "stress-test":
        seed = random.randrange(2**40)
        cases = [
            dict(
                args=bank.generate(p, seed + i),
                seed=seed + i,
                name=f"Seed {seed+i}",
                purpose="đồ thị ngẫu nhiên",
                group="Random",
            )
            for i in range(b.count)
        ]
        for c in cases:
            bank.check(p, c["args"])
    k = uid()
    jobs[k] = dict(exam=(active() or {}).get("id", ""))
    pool.submit(work, k, p, b.code, mode, cases)
    return k


@app.get("/api/jobs/{k}")
def poll(k: str):
    j = jobs[k]
    if (active() or {}).get("id", "") != j["exam"]:
        raise HTTPException(403)
    if "result" in j:
        jobs.pop(k, None)
    return j


class Exam(BaseModel):
    minutes: Literal[30, 45, 60, 90, 120]
    ids: list[str] = []
    group: str = ""
    count: int = Field(default=5, ge=1, le=5)
    mode: Literal["mock", "custom"] = "custom"


@app.post("/api/exams")
def start(b: Exam):
    if active():
        raise HTTPException(409, "Đang thi")
    if b.mode == "mock":
        if b.ids or b.group or b.count != 5:
            raise ValueError("Đề tổng hợp gồm đúng 5 câu do hệ thống chọn.")
        ids = exams.mock(random)
    else:
        choices = [
            p
            for p in bank.practice
            if not b.group or bank.problems[p]["group"] == b.group
        ]
        if (
            len(b.ids) > 5
            or len(set(b.ids)) != len(b.ids)
            or not set(b.ids) <= set(choices)
            or not b.ids
            and b.count > len(choices)
        ):
            raise ValueError("Chọn từ 1 đến 5 bài trong nhóm.")
        ids = b.ids or random.sample(choices, b.count)
    k = uid()
    return save(
        "exams",
        k,
        dict(
            id=k,
            mode=b.mode,
            points=[row["points"] for row in exams.plan] if b.mode == "mock" else None,
            ids=ids,
            end=time.time() + 60 * b.minutes,
            state="running",
            scores={},
        ),
    )


@app.get("/api/exams/{k}")
def exam(k: str):
    return get("exams", k)


def mark(e):
    try:
        for p in e["ids"]:
            if p in e["scores"]:
                continue
            r = execute(p, draft(p)["code"], "submit", suites[p], {}, e["id"])
            e["scores"][p] = r["id"]
            save("exams", e["id"], e)
        if e.get("points"):
            scores = {
                pid: get("submissions", e["scores"][pid])["score"] for pid in e["ids"]
            }
            e.update(exams.grade(e["ids"], e["points"], scores))
        e["state"] = "finished"
    except Exception:
        traceback.print_exc()
        e["state"] = "JE"
    save("exams", e["id"], e)


marking = set()


@app.post("/api/exams/{k}/finish")
def finish(k: str):
    with db.lock:
        e = exam(k)
        if e["state"] != "finished" and k not in marking:
            marking.add(k)
            e.update(state="grading", end=min(e["end"], time.time()))
            save("exams", k, e)
            pool.submit(mark, e).add_done_callback(lambda _: marking.discard(k))
    return e


def clock():
    while True:
        time.sleep(1)
        if (e := active()) and e["end"] <= time.time() and e["state"] != "JE":
            finish(e["id"])


threading.Thread(target=clock, daemon=True).start()
app.mount("/", StaticFiles(directory="dist", html=True, check_dir=False))
