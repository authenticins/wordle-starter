# Frontend Handoff

The backend is finished. The frontend in `frontend/` is still the starter page. This document
covers what the frontend needs: how to call the backend, and the product decisions already
made. The assessment's own requirements are in the [project README](../README.md), and the
reasons behind the backend are in the [backend design](designs/backend-design.md).

## Running it

```bash
docker compose up -d --build
```

```bash
cd frontend && npm install && npm run dev
```

- Backend: `http://localhost:8000`. Interactive API page: `http://localhost:8000/docs`.
- Frontend: open `http://localhost:5173` exactly. The backend rejects browser requests from
  any other address, including `http://127.0.0.1:5173` and port 5174, which Vite uses when
  5173 is busy.

## Endpoints

There is no sign-in. Send and receive JSON, with a `Content-Type: application/json` header on
the two `POST` requests.

| Action | Request | Body | Success |
|---|---|---|---|
| Start a game | `POST /games` | `{"word_length": 5}`: 5, 6, 7, 8 or `"random"` | 201, a game |
| List games | `GET /games` | None | 200, a list of games |
| Open a game | `GET /games/{id}` | None | 200, a game |
| Submit a guess | `POST /games/{id}/guesses` | `{"word": "slate"}` | 200, the updated game |
| Delete a game | `DELETE /games/{id}` | None | 204, no body |

`word_length` must be a number, not text: `"5"` is rejected.

Deleting works on open and completed games, removes the guesses too, and cannot be undone. The
204 response has no body, so do not parse it as JSON. A deleted game's answer can come up again
in a new game.

## The game object

Every endpoint except delete returns games in this shape:

```json
{
  "id": "ba09a92d-d32e-45ce-9fde-95a5a9191787",
  "word_length": 5,
  "max_guesses": 6,
  "status": "in_progress",
  "created_at": "2026-12-30T04:34:02.240938Z",
  "guesses": [
    { "word": "slate", "result": ["gray", "gray", "green", "gray", "green"] }
  ],
  "answer": null
}
```

- `status` is `in_progress`, `won` or `lost`.
- `guesses` is in the order played. `result` has one color per letter: `green`, `yellow` or
  `gray`.
- `answer` is null until the game is won or lost, then it is the word.
- Words are lowercase. Guesses may be sent in either case.
- Submitting a guess returns the whole updated game, so there is no need to load it again.
- `GET /games` returns every game: in progress first, then completed, newest first in each
  group. Keep that order.

## Errors

None of these use a turn. Except for the last row, `detail` is text that can be shown to the
player as it is.

| Status | `detail` | When |
|---|---|---|
| 422 | `Guess must be 5 letters` | Wrong length. The number matches the game. |
| 422 | `Not in word list` | Not a word, or a blocked word. Do not tell the player which. |
| 422 | `Already guessed` | Repeated in this game |
| 409 | `Game is already over` | The game was won or lost |
| 409 | `Guess could not be saved, please try again` | Two guesses arrived at the same moment |
| 404 | `Game not found` | Unknown game ID |
| 422 | A list, not text | The request was malformed, which means a bug in the frontend |

## Decisions already made

**Home screen**

- New-game buttons at the top: 5, 6, 7, 8 and Random. The server picks the random length.
- Game tiles below: in progress first, then completed.
- Show 12 completed games, then a "Show more" button.
- An in-progress tile shows the word length and guesses used. Clicking it resumes the game.
- A completed tile says "Completed", not won or lost, and shows the answer. Clicking it opens
  the finished game, view only.
- Hovering over a tile shows a delete button in its corner.
- Any number of games can be open at once, including several of the same length.

**Playing**

- The player can leave a game at any time and come back to it.
- Refreshing the page during a game reopens the same game.
- There is no give up or reveal answer option. Games are deleted from the home screen, not while
  playing.
- Keyboard colors are worked out in the frontend from `guesses`. The API does not send them.
- Block a second submit while the first is still being sent.

**When a game ends**

- Show whether the player won or lost. A Home button is the only action.

## Not decided yet

- The look: layout, colors, fonts and animation.
- Frontend tests, and whether the frontend also runs in Docker.
