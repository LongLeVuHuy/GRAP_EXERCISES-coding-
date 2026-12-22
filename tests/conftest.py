"""Never seed or update the learner's SQLite file during pytest."""

import os
from pathlib import Path
import tempfile
from uuid import uuid4

db_path = Path(tempfile.gettempdir()) / f"gj-{uuid4().hex}.db"
os.environ["GJ_DB"] = str(db_path)


def pytest_sessionfinish(session, exitstatus):
    from backend import db

    db.engine.dispose()
    db_path.unlink(missing_ok=True)
