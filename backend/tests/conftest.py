import os
from pathlib import Path

TEST_DB_PATH = Path(__file__).parent / "test_applypilot.db"
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB_PATH}"
os.environ["JWT_SECRET"] = "test-secret"

import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.database import engine  # noqa: E402
from app.main import app  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def _cleanup_test_db():
    yield
    engine.dispose()
    if TEST_DB_PATH.exists():
        try:
            TEST_DB_PATH.unlink()
        except PermissionError:
            pass  # Windows keeps a brief file-lock after dispose(); harmless in a gitignored test artifact.


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)
