import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from database import Game, create_tables, get_session, make_engine
from main import app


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


@pytest.fixture
def client(engine):
    """A test client that uses the temporary database.

    It isn't used as a context manager, because that would run the app's lifespan
    and open the real database.
    """

    def get_test_session():
        with Session(engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_test_session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def make_game(session):
    """Save a game with a known answer and return its ID."""

    def make(answer="crane", **fields):
        game = Game(answer=answer, word_length=len(answer), **fields)
        session.add(game)
        session.commit()
        return game.id

    return make
