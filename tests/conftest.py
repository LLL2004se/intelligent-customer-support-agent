import pytest

@pytest.fixture(autouse=True)
def isolated_db(monkeypatch, tmp_path):
    path = str(tmp_path / "test.db")
    monkeypatch.setattr("app.config.DATABASE_PATH", path)
    monkeypatch.setattr("app.db.DATABASE_PATH", path)
    from app.services.seed import seed_data
    seed_data(reset=True)
