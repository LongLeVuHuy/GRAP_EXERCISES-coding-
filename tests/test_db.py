def test_db(tmp_path):
    from backend import db

    old = db.engine
    db.engine = db.create_engine("sqlite:///" + str(tmp_path / "test.db"))
    try:
        db.meta.create_all(db.engine)
        db.save("user_drafts", "G01", {"code": "a"})
        b = db.backup()
        db.save("user_drafts", "G01", {"code": "b"})
        db.restore(b)
        import pytest

        with pytest.raises(ValueError):
            db.restore({**b, "user_drafts": {"G01": {}}})
        assert db.get("user_drafts", "G01")["code"] == "a"
    finally:
        db.engine = old
