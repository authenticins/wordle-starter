# Wordle Backend Design

**Status:** Reviewed and approved. No backend game code exists yet.

**Scope:** The backend and its database. The frontend is a separate, later design.

**How to read this document:** Part 1 is the feature specification. Part 2 is the
implementation plan. Decisions the owner made individually are marked **Approved**.
Everything else was approved with the document as a whole after its review.

# Part 1: Feature Specification

## 1.1 Problem Statement

This repository is a starter for a full stack Wordle assessment. The
[project README](../../README.md) defines the requirements. The backend is currently a
FastAPI app with a greeting route and a health check, in
[backend/main.py](../../backend/main.py). It cannot create a game, check a guess or save
anything.

In Wordle, a player guesses a secret word and gets a color for each letter:

- **Green:** the letter is in the answer, in this position.
- **Yellow:** the letter is in the answer, in a different position.
- **Gray:** the letter is not in the answer, or every copy of it is already matched to
  another letter of the guess.

This version differs from the original in two ways set by the README: the player can play
any number of games, and the answer has 5 to 8 letters. A word of N letters gives N+1
guesses.

## 1.2 Goals

- Create a game with 5, 6, 7 or 8 letters, or a random one of those lengths.
- Accept guesses, check that they are real words, and return a color for each letter.
- Load a saved game, and list all saved games.
- Keep games after a server restart.
- Keep the answer out of every API response until the game is over.
- Avoid repeating an answer until every answer of that length has been used.

## 1.3 Non-Goals

- **Accounts, sign-in or multiple players.** One person plays, on their own computer.
- **Frontend work.** This includes its appearance, keyboard colors and tests.
- **Running the frontend in Docker.** To be revisited with the frontend design.
- **Giving up, revealing the answer or deleting a game.** The player must finish a game to
  see its answer.
- **Public deployment.**

## 1.4 Game Rules

| Rule | Status |
|---|---|
| Lengths are 5 to 8, or random. The server makes the random choice. | Approved |
| A game allows word length + 1 guesses. | Approved |
| Any number of games can be open at once, including several of the same length. | Approved |
| A player can leave a game and return to it. Leaving does not change the game. | Approved |
| Repeating a guess within a game is rejected and does not use a turn. | Approved |
| An invalid guess is rejected and does not use a turn. | Approved |
| A blocked word gets the same message as gibberish. | Approved |
| A new game uses an answer from an earlier game, open or completed, only when every answer of that length has been used. It then picks at random from all of them. | Approved |
| A random game picks each of the four lengths with equal probability. | Approved |

A game is **won** when a guess equals the answer, including on the last turn. It is
**lost** when the last turn is used without a match.

## 1.5 Proposed Architecture

The backend stays a single FastAPI process in the existing Docker container. It has two
data sources:

| Source | Holds | Changes while running? |
|---|---|---|
| Text files in `backend/words/` | Allowed guesses and possible answers | No |
| SQLite file `backend/wordle.db` | Games and the guesses made in them | Yes |

**Word data (Approved).** `guesses.txt` holds the allowed guesses and `answers.txt` holds the
possible answers. Slurs and explicit or distressing words were removed from both when they
were created, so a blocked word is one that is missing from `guesses.txt`. Section 2.2 puts
122 of them back as guesses only. Answers are common words, with no plurals (a project README
rule) and no regular "-ed" past tenses. Every answer is also an allowed guess. Sources and
licenses are in [backend/words/README.md](../../backend/words/README.md).

Both files are read once, at startup. Allowed guesses go into one set covering all lengths.
Answers go into one list per length, because choosing a random answer needs a list.

**Creating a game:** choose the length, look up the answers of that length already in
`games`, pick a new one, save the game and return it.

**Handling a guess:**

1. Load the game and its guesses from SQLite.
2. Validate the guess (section 1.7).
3. Save the guess, and the new status if the game is now won or lost, in one transaction.
4. Work out the colors and return the updated game.

**Colors (Approved).** The server calculates colors from the guess and the answer whenever
it returns a game. They are not stored, so they cannot disagree with the saved words.

**Hiding the answer (Approved).** Database records are never returned directly. Every
endpoint that returns a game builds it through one shared conversion step, which sets the
answer to null while the game is in progress. The answer must not appear in error messages
or logs.

## 1.6 Data Model

The tables and their columns are Approved.

**`games`**

| Column | Type | Rules |
|---|---|---|
| `id` | Text | Primary key. A random UUID (version 4). |
| `answer` | Text | Required. Lowercase. |
| `word_length` | Integer | Required. 5 to 8. |
| `status` | Text | Required. `in_progress`, `won` or `lost`. |
| `created_at` | Timestamp | Required. UTC. |

**`guesses`**

| Column | Type | Rules |
|---|---|---|
| `game_id` | Text | Primary key, part 1. References `games.id`. |
| `guess_number` | Integer | Primary key, part 2. Starts at 1. |
| `word` | Text | Required. Lowercase. |

The primary key stops two submissions from saving the same turn. The database enforces
required values and primary keys. The application enforces the allowed lengths, the status
values and the link to `games`.

## 1.7 API

The four actions are Approved, along with their paths, status codes and message text.

| Action | Request | Success |
|---|---|---|
| Create a game | `POST /games` with `word_length`: 5, 6, 7, 8 or `"random"` | 201, the game |
| List games | `GET /games` | 200, a list of games |
| Load a game | `GET /games/{id}` | 200, the game |
| Submit a guess | `POST /games/{id}/guesses` with `word` | 200, the updated game |

**The game object.** All four actions use the same shape:

| Field | Content |
|---|---|
| `id` | Game ID |
| `word_length` | 5 to 8. For a random game, the length that was chosen. |
| `max_guesses` | Word length + 1. Calculated, not stored. |
| `status` | `in_progress`, `won` or `lost` |
| `created_at` | ISO 8601, in UTC, ending in `Z` |
| `guesses` | In order. Each has `word` and `result`, a list of `green`, `yellow` or `gray`. |
| `answer` | Null while in progress. The answer once the game is won or lost. |

**List order (Approved).** In-progress games come first, and each group is sorted newest
first by `created_at`. The list returns every game. The planned frontend shows 12 completed
games at a time and labels won and lost games "Completed". The API returns `won` or `lost`
because the README requires the player to see which happened.

**Guess validation.** The guess is converted to lowercase and surrounding spaces are
removed. Checks run in this order, and the first failure is returned:

| Check | Status code | Message |
|---|---|---|
| The game exists | 404 | Game not found |
| The game is in progress | 409 | Game is already over |
| The length matches the game | 422 | Guess must be N letters |
| The word is in the allowed guesses | 422 | Not in word list |
| The word is new in this game | 422 | Already guessed |

The message is returned as text in the `detail` field. If two submissions collide on the same
turn, the second gets 409 with "Guess could not be saved, please try again".

Loading a game or submitting a guess with an unknown ID returns 404. IDs are treated as text,
so a malformed ID is also not found.

Malformed requests, including an unsupported `word_length`, use FastAPI's standard 422
response, whose `detail` is a list, not text.

## 1.8 Alternatives Considered

| Alternative | Why it was rejected |
|---|---|
| **Memory only, no database** | Games would be lost on restart. |
| **PostgreSQL** | Needs a second container. One local player does not need it. |
| **Python's built-in `sqlite3`** instead of SQLModel | Adds no dependency, but the SQL is written by hand. SQLModel describes tables as Python classes. |
| **Words stored in SQLite** | The words never change while running, so a query per guess adds work with no benefit. |
| **Other ways to hold the words** (regex, list search, a set per length, one combined list) | Slower, or more complex with no useful gain. |
| **Storing the colors** | Duplicates data that can be calculated from the saved words. |
| **A separate record of used answers** | Duplicates `games`. An in-memory version would be lost on restart. |
| **Scoring in the browser** | The browser would need the answer, so the player could read it. |
| **Block lists checked while running** | Unnecessary: blocked words are already left out of both files. |
| **Keeping the player in a game until it ends** | A stuck player would have to waste guesses to leave. |

## 1.9 Risks and Mitigations

| Risk | Mitigation |
|---|---|
| **The answer leaks through a response.** | One shared conversion step, and tests that check every endpoint during a game. |
| **Repeated letters are scored wrongly.** | Fixed test cases for repeated letters (section 2.4). |
| **Two submissions arrive together.** | The primary key on `guesses`, and one transaction per guess. |
| **Other devices on the network can reach the API.** The current compose file publishes port 8000 on all network interfaces, and there is no sign-in. | Approved: publish it on `127.0.0.1` only. |
| **The word lists contain an unsuitable or missing word.** They were cleaned with tags, pattern searches and samples, not read in full. | To stop a word being an answer, remove it from `answers.txt` only. It can still be guessed. To ban it completely, remove it from both files. After either edit, run the tests and restart the server. |
| **The table structure changes later.** There is no migration tool. | Accepted for a local project. Delete `wordle.db`, which erases saved games. |

**Accepted limits**

- `answers.txt` is in a public repository, so a player can read all possible answers, but
  not which one a game uses.
- A player can read the current answer by opening `wordle.db` on their own computer.
- An open game cannot be won if its answer is removed from `guesses.txt`.
- The game list grows without limit. This is acceptable for one player.

# Part 2: Implementation Plan

## 2.1 Files

| File | Action | Content |
|---|---|---|
| `backend/words/guesses.txt` | Modify | Add the restored words |
| `backend/game_words.py` | Create | Loads both word files when imported. Checks whether a word is an allowed guess. Returns an answer for a length and a set of used answers. |
| `backend/scoring.py` | Create | Takes a guess and an answer, and returns a list of colors. No database or web code. |
| `backend/database.py` | Create | The tables, table creation, the session dependency and saving a guess |
| `backend/schemas.py` | Create | Request and response models, and the shared conversion step |
| `backend/main.py` | Modify | Add the lifespan handler, the four endpoints and the validation order. Keep the CORS setup, `/` and `/health`. |
| `backend/requirements.txt` | Modify | Add `sqlmodel`, `pytest` and `httpx` |
| `backend/tests/conftest.py` | Create | Shared test setup |
| `backend/tests/test_game_words.py` | Create | Word tests |
| `backend/tests/test_scoring.py` | Create | Scoring tests |
| `backend/tests/test_database.py` | Create | Storage tests |
| `backend/tests/test_api.py` | Create | API tests |
| `docker-compose.yml` | Modify | Publish the port as `127.0.0.1:8000:8000` |
| `.gitignore` | Modify | Ignore `backend/wordle.db` |
| `README.md` | Modify | Update the project structure diagram, list the four endpoints and add the test command |

`httpx` is required by FastAPI's test client. The word module is not called `words.py` to
avoid confusion with the `words/` folder.

## 2.2 Phase 1: Restore Allowed Words

Add these 122 words to `guesses.txt`, keeping it in alphabetical order. Do not add them to
`answers.txt`: they can be guessed, but are never the secret word. Slurs,
swear words, insults, and words for sexual acts or sexual violence stay blocked.

- **Violence and history (65):** abort, aborted, aborter, aborters, aborting, abortion, aborts, behead, beheaded, beheads, castrate, castrati, castrato, enslave, enslaved, enslaver, enslaves, genocide, gestapo, gestapos, homicide, lynch, lynched, lyncher, lynchers, lynches, lynching, massacre, murder, murdered, murderee, murderer, murders, mutilate, nazified, nazifies, nazify, nazis, pogrom, pogromed, pogroms, racism, racisms, racist, racists, sadism, sadisms, sadist, sadistic, sadists, slave, slaved, slaver, slavers, slavery, slaves, slaving, suicidal, suicide, suicided, suicides, torture, tortured, torturer, tortures
- **Anatomy and medicine (57):** clitoral, clitoric, clitoris, condom, condoms, enema, enemas, enemata, fecal, feces, foreskin, genital, genitals, herpes, labia, nipple, nippled, nipples, penes, penile, penis, penises, phalli, phallic, phallus, pubes, pubic, pubis, recta, rectal, rectally, rectum, rectums, scrota, scrotal, scrotum, scrotums, semen, semens, sperm, sperms, syphilis, testes, testicle, testis, urinate, urinated, urinates, vagina, vaginae, vaginal, vaginas, vulva, vulvae, vulval, vulvar, vulvas

**Done when:** `guesses.txt` has 75,101 unique words, `answers.txt` still has 12,387, and
every answer is in `guesses.txt`. Check the counts, order and duplicates with a one-off script,
which is not committed.

In the phase 1 commit, replace the word list above with its two group names and counts.

## 2.3 Phase 2: Word Loading

1. Add the three new packages to `requirements.txt`. Use minimum versions, like the existing
   entries, set to the release installed during this phase. Rebuild with
   `docker compose up -d --build`.
2. Read both files when the module is imported. A missing file raises an error, so the app
   serves no requests.
3. Store guesses in one immutable set, and answers in a list for each length.
4. To pick an answer, take the length and the set of answers already used. Choose at random
   from the unused answers of that length, or from all of them if none are left.

**Tests:** both lists contain only lowercase words of 5 to 8 letters; every answer is an
allowed guess; a picked answer has the requested length; used answers are skipped; an answer
is still returned when all have been used; loading from a folder without the files raises an
error.

## 2.4 Phase 3: Scoring

Scoring takes a guess and an answer of equal length and returns one color per letter:

1. Mark every exact position match green.
2. Count the unmatched copies of each letter in the answer.
3. Go through the other guess letters from left to right. If an unmatched copy of the letter
   remains, mark it yellow and reduce that letter's count. Otherwise mark it gray.

**Tests:**

| Answer | Guess | Expected result |
|---|---|---|
| crane | crane | green, green, green, green, green |
| crane | slate | gray, gray, green, gray, green |
| crane | eerie | gray, gray, yellow, gray, green |
| speed | erase | yellow, gray, gray, yellow, yellow |
| apple | paper | yellow, yellow, green, yellow, gray |
| crane | moist | gray, gray, gray, gray, gray |

## 2.5 Phase 4: Storage

1. Add `backend/wordle.db` to `.gitignore`.
2. Define the two tables from section 1.6.
3. Store the database at `backend/wordle.db`, located relative to the code and not to the
   folder the server is started from.
4. Create missing tables in FastAPI's lifespan handler. Do not change existing ones.
5. Give each request its own session through a FastAPI dependency. Tests override that
   dependency with a session on a temporary database file, one per test, and create its
   tables themselves. They use the test client without starting the app's lifespan, so
   `wordle.db` is never opened. The shared setup is in `backend/tests/conftest.py`.

The compose file already shares `backend/` with the container, so the database file remains
when the container is replaced.

**Tests:** missing tables are created; creating tables a second time keeps existing data; a
second guess with the same number in the same game is rejected.

## 2.6 Phase 5: API

1. Add the shared conversion step described in section 1.5. It adds the UTC marker to
   `created_at` and calculates `max_guesses`.
2. Add the four endpoints from section 1.7.
3. Update `docker-compose.yml` and `README.md`.

Tests that need a known answer save a game with that answer directly in the temporary
database.

**Tests:**

- Creating a game works for 5, 6, 7, 8 and random. 4, 9, `"5"` as text and any other text
  are rejected.
- Each game has word length + 1 guesses.
- Each validation failure returns its code and message, and does not use a turn.
- Uppercase guesses and surrounding spaces are accepted.
- A correct guess wins, including on the last turn. Using every turn without a correct
  guess loses.
- A finished game rejects further guesses.
- `answer` is null in the create, list, load and guess responses during a game, and present
  after a win and after a loss.
- `created_at` ends in `Z`.
- Loading and guessing both return 404 for an unknown ID and for a malformed ID.
- When saving a guess reports a collision, the response is 409 with its message and no turn is
  used. The test replaces the save step with one that reports a collision.
- A second game of the same length gets a different answer.
- The list puts in-progress games first, and sorts each group newest first.
- A saved game can be loaded through a new database connection.

## 2.7 Verification and Commits

- With the backend running, run the tests in the container with `docker compose exec backend python -m pytest`.
- After phase 5, rebuild with `docker compose up -d --build`, play one game through the API, restart the container
  and confirm the game is still there.
- Commit after each phase, once its tests pass. After each phase, the server starts and
  `/health` responds.
