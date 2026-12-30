import random
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, col, select

import database
from database import IN_PROGRESS, LOST, WON, Game, GuessCollisionError
from game_words import WORD_LENGTHS, is_allowed_guess, pick_answer
from schemas import CreateGameRequest, GameResponse, GuessRequest, to_response


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    database.create_tables(database.engine)
    yield


app = FastAPI(lifespan=lifespan)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

SessionDep = Annotated[Session, Depends(database.get_session)]


@app.get("/")
def read_root():
    return {"message": "Hello World"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}


@app.post("/games", status_code=201)
def create_game(request: CreateGameRequest, session: SessionDep) -> GameResponse:
    length = request.word_length
    if length == "random":
        length = random.choice(WORD_LENGTHS)

    used = set(session.exec(select(Game.answer).where(Game.word_length == length)))
    game = Game(answer=pick_answer(length, used), word_length=length)
    session.add(game)
    session.commit()
    return to_response(game)


@app.get("/games")
def list_games(session: SessionDep) -> list[GameResponse]:
    """All games: in progress first, then completed, newest first in each group."""
    games = session.exec(
        select(Game).order_by(col(Game.status) != IN_PROGRESS, col(Game.created_at).desc())
    )
    return [to_response(game) for game in games]


@app.get("/games/{game_id}")
def get_game(game_id: str, session: SessionDep) -> GameResponse:
    return to_response(find_game(game_id, session))


@app.delete("/games/{game_id}", status_code=204)
def delete_game(game_id: str, session: SessionDep) -> None:
    game = find_game(game_id, session)
    database.delete_game(session, game.id)


@app.post("/games/{game_id}/guesses")
def submit_guess(game_id: str, request: GuessRequest, session: SessionDep) -> GameResponse:
    game = find_game(game_id, session)
    word = request.word.strip().lower()
    check_guess(game, word)

    guess_number = len(game.guesses) + 1
    if word == game.answer:
        status = WON
    elif guess_number == game.max_guesses:
        status = LOST
    else:
        status = IN_PROGRESS

    try:
        database.save_guess(session, game, guess_number, word, status)
    except GuessCollisionError:
        raise HTTPException(409, "Guess could not be saved, please try again") from None
    return to_response(game)


def find_game(game_id: str, session: Session) -> Game:
    game = session.get(Game, game_id)
    if game is None:
        raise HTTPException(404, "Game not found")
    return game


def check_guess(game: Game, word: str) -> None:
    """Reject a guess that breaks a rule. Rejected guesses don't use a turn."""
    if game.status != IN_PROGRESS:
        raise HTTPException(409, "Game is already over")
    if len(word) != game.word_length:
        raise HTTPException(422, f"Guess must be {game.word_length} letters")
    if not is_allowed_guess(word):
        raise HTTPException(422, "Not in word list")
    if any(guess.word == word for guess in game.guesses):
        raise HTTPException(422, "Already guessed")
