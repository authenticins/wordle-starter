"""Saved games: tables, connection and saving a guess."""

import uuid
from collections.abc import Iterator
from datetime import UTC, datetime
from pathlib import Path

from sqlalchemy import Engine
from sqlalchemy.exc import IntegrityError
from sqlmodel import Field, Relationship, Session, SQLModel, col, create_engine, delete

DATABASE_PATH = Path(__file__).parent / "wordle.db"

IN_PROGRESS = "in_progress"
WON = "won"
LOST = "lost"


class Game(SQLModel, table=True):
    __tablename__ = "games"

    id: str = Field(default_factory=lambda: str(uuid.uuid4()), primary_key=True)
    answer: str
    word_length: int
    status: str = IN_PROGRESS
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    # Loaded together with the games, so listing games doesn't run a query per game.
    guesses: list["Guess"] = Relationship(
        sa_relationship_kwargs={"order_by": "Guess.guess_number", "lazy": "selectin"}
    )

    @property
    def max_guesses(self) -> int:
        return self.word_length + 1


class Guess(SQLModel, table=True):
    __tablename__ = "guesses"

    # The two-part key stops two submissions from saving the same turn.
    game_id: str = Field(foreign_key="games.id", primary_key=True)
    guess_number: int = Field(primary_key=True)
    word: str


class GuessCollisionError(Exception):
    """Another submission has already saved this turn."""


def make_engine(path: Path) -> Engine:
    # FastAPI may use a request's session from more than one thread.
    return create_engine(f"sqlite:///{path}", connect_args={"check_same_thread": False})


engine = make_engine(DATABASE_PATH)


def create_tables(engine: Engine) -> None:
    """Create any missing tables. Existing tables and data are left alone."""
    SQLModel.metadata.create_all(engine)


def get_session() -> Iterator[Session]:
    with Session(engine) as session:
        yield session


def save_guess(session: Session, game: Game, guess_number: int, word: str, status: str) -> None:
    """Save a guess and the game's new status together, or neither."""
    session.add(Guess(game_id=game.id, guess_number=guess_number, word=word))
    game.status = status
    try:
        session.commit()
    except IntegrityError as error:
        session.rollback()
        raise GuessCollisionError from error


def delete_game(session: Session, game_id: str) -> None:
    """Delete a game and its guesses together, or neither."""
    session.exec(delete(Guess).where(col(Guess.game_id) == game_id))
    session.exec(delete(Game).where(col(Game.id) == game_id))
    session.commit()
