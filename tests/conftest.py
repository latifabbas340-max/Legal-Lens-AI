import sys
from pathlib import Path
import pytest

# Make `app` importable when pytest is launched from the repository root or backend folder.
BACKEND_DIR = Path(__file__).resolve().parents[1]
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

@pytest.fixture
def isolated_db(monkeypatch, tmp_path):
    from app import config, db
    test_path = tmp_path / "test.db"
    monkeypatch.setattr(config, "DB_PATH", test_path)
    monkeypatch.setattr(db, "DB_PATH", test_path)
    db.initialize()
    return test_path
  
