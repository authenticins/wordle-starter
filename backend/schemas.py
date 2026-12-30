"""What the API accepts and returns."""

from datetime import UTC, datetime
from typing import Literal

from pydantic import BaseModel

from database import IN_PROGRESS, Game
from scoring import Color, score_guess


class CreateGameRequest(BaseModel):
    word_length: Literal[5, 6, 7, 8, "random"]


class GuessRequest(BaseModel):
    word: str


class GuessResult(BaseModel):
    word: str
    result: list[Color]


class GameResponse(BaseModel):
    id: str
    word_length: int
    max_guesses: int
    status: Literal["in_progress", "won", "lost"]
    created_at: datetime
    guesses: list[GuessResult]
    answer: str | None


def to_response(game: Game) -> GameResponse:
    """Convert a saved game for the API, hiding the answer until the game is over.

    Every endpoint that returns a game must use this.
    """
    return GameResponse(
        id=game.id,
        word_length=game.word_length,
        max_guesses=game.max_guesses,
        status=game.status,
        # SQLite drops the timezone. Times are always saved in UTC.
        created_at=game.created_at.replace(tzinfo=UTC),
        guesses=[
            GuessResult(word=guess.word, result=score_guess(guess.word, game.answer))
            for guess in game.guesses
        ],
        answer=None if game.status == IN_PROGRESS else game.answer,
    )
