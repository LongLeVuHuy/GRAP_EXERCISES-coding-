import os, time, uuid, threading
from sqlalchemy import create_engine, Table, Column, String, JSON, MetaData, select
from sqlalchemy.dialects.sqlite import insert

engine = create_engine("sqlite:///" + os.getenv("GJ_DB", "graphjudge.db"))
meta = MetaData()
tables = {
    n: Table(
        n,
        meta,
        Column("id", String, primary_key=True),
        Column("data", JSON, nullable=False),
    )
    for n in "problems test_cases submissions submission_results user_drafts practice_sessions bookmarks custom_test_cases settings exams".split()
}
meta.create_all(engine)
lock = threading.RLock()


def save(n, k, data, con=None):
    t = tables[n]
    if con is None:
        with lock, engine.begin() as c:
            return save(n, k, data, c)
    con.execute(
        insert(t)
        .values(id=k, data=data)
        .on_conflict_do_update(index_elements=["id"], set_={"data": data})
    )
    return data


def get(n, k, default=None):
    t = tables[n]
    with engine.connect() as c:
        row = c.execute(select(t.c.data).where(t.c.id == k)).first()
        return row[0] if row else default


def rows(n):
    with engine.connect() as c:
        return dict(c.execute(select(tables[n])).all())


def uid():
    return uuid.uuid4().hex


def backup():
    return {n: rows(n) for n in tables if n not in ("problems", "test_cases")}


def restore(data):
    required = {
        "submissions": {
            "pid",
            "time",
            "score",
            "groups",
            "code",
            "id",
            "mode",
            "passed",
            "failed",
            "errors",
            "status",
        },
        "exams": {"id", "ids", "end", "scores", "state"},
        "user_drafts": {"code"},
        "custom_test_cases": {"pid", "input"},
        "settings": set(),
    }
    if set(data) != set(tables) - {"problems", "test_cases"}:
        raise ValueError("Sai định dạng")
    for n, items in data.items():
        if not isinstance(items, dict):
            raise ValueError(n)
        for k, v in items.items():
            if n in required and (type(v) != dict or not required[n] <= v.keys()):
                raise ValueError(n)
            if n == "user_drafts" and type(v["code"]) != str:
                raise ValueError(n)
            if n == "exams" and v["state"] != "finished":
                raise ValueError(n)
            if n == "submissions" and (
                k != v["id"]
                or type(v["score"]) != int
                or type(v["time"]) not in (int, float)
            ):
                raise ValueError(n)
            if n == "bookmarks" and type(v) != bool:
                raise ValueError(n)
            if n == "submission_results" and (
                type(v) != list or not all(type(x) == dict and "status" in x for x in v)
            ):
                raise ValueError(n)
            if n == "practice_sessions" and type(v) != int:
                raise ValueError(n)
    if set(data["submissions"]) != set(data["submission_results"]):
        raise ValueError("Thiếu kết quả")

    with lock, engine.begin() as c:
        for n, items in data.items():
            c.execute(tables[n].delete())
            for k, v in items.items():
                save(n, k, v, c)
