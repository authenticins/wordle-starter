from datetime import UTC, datetime, timedelta

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, select

import database
import game_words
from database import Game, Guess, GuessCollisionError, get_session, make_engine
from main import app

WRONG_GUESSES = ["slate", "moist", "pound", "light", "brick", "jumpy"]


def guess(client, game_id, word):
    return client.post(f"/games/{game_id}/guesses", json={"word": word})


def load(client, game_id):
    return client.get(f"/games/{game_id}").json()


# Creating games


@pytest.mark.parametrize("length", [5, 6, 7, 8])
def test_create_game(client, length):
    response = client.post("/games", json={"word_length": length})
    game = response.json()

    assert response.status_code == 201
    assert game["word_length"] == length
    assert game["max_guesses"] == length + 1
    assert game["status"] == "in_progress"
    assert game["guesses"] == []


def test_create_random_length_game(client):
    response = client.post("/games", json={"word_length": "random"})
    assert response.status_code == 201
    assert response.json()["word_length"] in {5, 6, 7, 8}


@pytest.mark.parametrize("length", [4, 9, "5", "long", None])
def test_other_lengths_are_rejected(client, length):
    assert client.post("/games", json={"word_length": length}).status_code == 422


def test_second_game_of_the_same_length_gets_a_different_answer(client, session, monkeypatch):
    monkeypatch.setitem(game_words.ANSWERS, 5, ["crane", "glass"])
    client.post("/games", json={"word_length": 5})
    client.post("/games", json={"word_length": 5})
    assert set(session.exec(select(Game.answer))) == {"crane", "glass"}


# Guessing


def test_guess_returns_colors(client, make_game):
    response = guess(client, make_game("crane"), "slate")
    assert response.status_code == 200
    assert response.json()["guesses"] == [
        {"word": "slate", "result": ["gray", "gray", "green", "gray", "green"]}
    ]


def test_uppercase_and_surrounding_spaces_are_accepted(client, make_game):
    response = guess(client, make_game("crane"), "  SLATE ")
    assert response.status_code == 200
    assert response.json()["guesses"][0]["word"] == "slate"


@pytest.mark.parametrize(
    ("word", "message"),
    [
        ("slates", "Guess must be 5 letters"),
        ("abcde", "Not in word list"),
        ("slate", "Already guessed"),
    ],
)
def test_invalid_guess_does_not_use_a_turn(client, make_game, word, message):
    game_id = make_game("crane")
    guess(client, game_id, "slate")

    response = guess(client, game_id, word)

    assert response.status_code == 422
    assert response.json()["detail"] == message
    assert len(load(client, game_id)["guesses"]) == 1


def test_correct_guess_wins(client, make_game):
    assert guess(client, make_game("crane"), "crane").json()["status"] == "won"


def test_correct_guess_on_the_last_turn_wins(client, make_game):
    game_id = make_game("crane")
    for word in WRONG_GUESSES[:5]:
        assert guess(client, game_id, word).json()["status"] == "in_progress"
    assert guess(client, game_id, "crane").json()["status"] == "won"


def test_using_every_turn_loses(client, make_game):
    game_id = make_game("crane")
    for word in WRONG_GUESSES[:5]:
        assert guess(client, game_id, word).json()["status"] == "in_progress"
    assert guess(client, game_id, WRONG_GUESSES[5]).json()["status"] == "lost"


@pytest.mark.parametrize("status", ["won", "lost"])
def test_finished_game_rejects_guesses(client, make_game, status):
    response = guess(client, make_game("crane", status=status), "slate")
    assert response.status_code == 409
    assert response.json()["detail"] == "Game is already over"


def test_collision_returns_409_and_does_not_use_a_turn(client, make_game, monkeypatch):
    def collide(*args):
        raise GuessCollisionError

    game_id = make_game("crane")
    monkeypatch.setattr(database, "save_guess", collide)

    response = guess(client, game_id, "slate")

    assert response.status_code == 409
    assert response.json()["detail"] == "Guess could not be saved, please try again"
    assert load(client, game_id)["guesses"] == []


# Hiding the answer


def test_answer_is_hidden_during_a_game(client, session):
    created = client.post("/games", json={"word_length": 5})
    game_id = created.json()["id"]
    answer = session.get(Game, game_id).answer
    wrong = next(word for word in WRONG_GUESSES if word != answer)

    responses = [
        created,
        guess(client, game_id, wrong),
        client.get(f"/games/{game_id}"),
        client.get("/games"),
    ]

    for response in responses:
        assert response.is_success
        assert answer not in response.text
    assert load(client, game_id)["answer"] is None


@pytest.mark.parametrize("last_guess", ["crane", "jumpy"])
def test_answer_is_shown_after_a_win_or_a_loss(client, make_game, last_guess):
    game_id = make_game("crane")
    for word in WRONG_GUESSES[:5]:
        guess(client, game_id, word)

    assert guess(client, game_id, last_guess).json()["answer"] == "crane"
    assert load(client, game_id)["answer"] == "crane"
    assert client.get("/games").json()[0]["answer"] == "crane"


# Loading and listing


@pytest.mark.parametrize("game_id", ["00000000-0000-4000-8000-000000000000", "abc"])
def test_unknown_or_malformed_id_returns_404(client, game_id):
    responses = [
        client.get(f"/games/{game_id}"),
        guess(client, game_id, "slate"),
        client.delete(f"/games/{game_id}"),
    ]
    for response in responses:
        assert response.status_code == 404
        assert response.json()["detail"] == "Game not found"


def test_created_at_is_utc(client):
    game = client.post("/games", json={"word_length": 5}).json()
    assert game["created_at"].endswith("Z")
    age = datetime.now(UTC) - datetime.fromisoformat(game["created_at"])
    assert timedelta(0) <= age < timedelta(minutes=1)
    assert load(client, game["id"])["created_at"] == game["created_at"]


def test_list_puts_in_progress_first_then_newest(client, make_game):
    def day(number):
        return datetime(2026, 1, number, tzinfo=UTC)

    old_open = make_game("crane", created_at=day(1))
    old_done = make_game("glass", created_at=day(2), status="won")
    new_open = make_game("slate", created_at=day(3))
    new_done = make_game("moist", created_at=day(4), status="lost")

    ids = [game["id"] for game in client.get("/games").json()]
    assert ids == [new_open, old_open, new_done, old_done]


def test_saved_game_loads_through_a_new_connection(client, make_game, tmp_path):
    game_id = make_game("crane")
    guess(client, game_id, "slate")
    new_engine = make_engine(tmp_path / "test.db")

    def get_new_session():
        with Session(new_engine) as session:
            yield session

    app.dependency_overrides[get_session] = get_new_session
    game = load(TestClient(app), game_id)
    new_engine.dispose()

    assert [g["word"] for g in game["guesses"]] == ["slate"]


# Deleting


@pytest.mark.parametrize("status", ["in_progress", "won", "lost"])
def test_delete_removes_only_that_game_and_its_guesses(client, session, make_game, status):
    deleted = make_game("crane")
    kept = make_game("glass")
    guess(client, deleted, "slate")
    guess(client, kept, "moist")
    session.get(Game, deleted).status = status
    session.commit()

    response = client.delete(f"/games/{deleted}")

    assert response.status_code == 204
    assert response.content == b""
    assert client.get(f"/games/{deleted}").status_code == 404
    assert [game["id"] for game in client.get("/games").json()] == [kept]
    assert session.exec(select(Guess.game_id)).all() == [kept]


def test_deleting_twice_returns_404(client, make_game):
    game_id = make_game("crane")
    client.delete(f"/games/{game_id}")
    assert client.delete(f"/games/{game_id}").status_code == 404
