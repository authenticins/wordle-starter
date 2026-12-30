import pytest
from sqlmodel import Session

from database import create_tables, make_engine


@pytest.fixture
def engine(tmp_path):
    """A temporary database for one test."""
    engine = make_engine(tmp_path / "test.db")
    create_tables(engine)
    yield engine
    engine.dispose()


@pytest.fixture
def session(engine):
    with Session(engine) as session:
        yield session
