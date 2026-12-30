# Wordle Backend Design

**Status:** Draft for review. No backend game code exists yet.

**Scope:** The backend and its database. The frontend is a separate, later design.

**How to read this document:** Part 1 is the feature specification. Part 2 is the
implementation plan. Each decision is marked **Approved** (the owner agreed to it) or
**Proposed** (drafted here, not yet confirmed). Section 1.10 lists what still needs an
answer from the owner.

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
- **Gray:** the letter is not in the answer, or every copy of it is already accounted for.

This version differs from the original in two ways set by the README: the player can play
any number of games, and the answer has 5 to 8 letters. A word of N letters gives N+1
guesses.

## 1.2 Goals

- Create a game with 5, 6, 7 or 8 letters, or a random one of those lengths.
- Accept guesses, check that they are real words, and return a color for each letter.
- Load a saved game, and list all saved games.
- Keep games after a server restart.
- Keep the answer out of every API response until the game is over.
- Avoid giving the player an answer they have already had.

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
| A new game never uses an answer from an earlier game, open or completed. | Approved |
| When every answer of a length has been used, reuse the one used longest ago. | Approved |
| A random game picks each of the four lengths with equal probability. | Proposed |

A game is **won** when a guess equals the answer, including on the last turn. It is
**lost** when the last turn is used without a match.

## 1.5 Proposed Architecture

The backend stays a single FastAPI process in the existing Docker container. It has two
data sources:

| Source | Holds | Changes while running? |
|---|---|---|
| Text files in `backend/words/` | Allowed guesses and possible answers | No |
| SQLite file `backend/wordle.db` | Games and the guesses made in them | Yes |

**Word data (Approved).** Both files are read once, at startup. Allowed guesses go into one
set covering all lengths. Answers go into one list per length, because choosing a random
answer needs a list. Every answer is also an allowed guess. Sources and licenses are in
[backend/words/README.md](../../backend/words/README.md).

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

The two tables and their purpose are Approved. Exact types and constraints are Proposed.

**`games`**

| Column | Type | Rules |
|---|---|---|
| `id` | Text | Primary key. A random UUID (version 4). |
| `answer` | Text | Required. Lowercase. |
| `word_length` | Integer | Required. 5 to 8. |
| `max_guesses` | Integer | Required. `word_length` + 1. |
| `status` | Text | Required. `in_progress`, `won` or `lost`. |
| `created_at` | Timestamp | Required. UTC. |

**`guesses`**

| Column | Type | Rules |
|---|---|---|
| `id` | Integer | Primary key, assigned automatically. |
| `game_id` | Text | Required. References `games.id`. |
| `guess_number` | Integer | Required. Starts at 1. |
| `word` | Text | Required. Lowercase. |

Two uniqueness rules apply to `guesses`: `game_id` with `guess_number`, and `game_id` with
`word`. They stop a double submission from saving one turn twice or repeating a word.

No table of used answers is needed, because `games` already records them.

## 1.7 API

The four actions are Approved. Paths, status codes and message text are Proposed.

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
| `max_guesses` | Word length + 1 |
| `status` | `in_progress`, `won` or `lost` |
| `created_at` | UTC timestamp |
| `guesses` | In order. Each has `word` and `result`, a list of `green`, `yellow` or `gray`. |
| `answer` | Null while in progress. The answer once the game is won or lost. |

**List order.** In-progress games come first (Approved), and each group is sorted newest
first by `created_at` (Approved). The list returns every game. Showing 12 completed games
with a "Show more" button is left to the frontend (Proposed).

**The word "Completed".** The planned home screen labels won and lost games "Completed".
The API still returns `won` or `lost`, because the README requires the player to see which
happened when a game ends.

**Guess validation.** The guess is converted to lowercase and surrounding spaces are
removed. Checks run in this order, and the first failure is returned:

| Check | Status code | Message |
|---|---|---|
| The game exists | 404 | Game not found |
| The game is in progress | 409 | Game is already over |
| The length matches the game | 422 | Guess must be N letters |
| The word is in the allowed guesses | 422 | Not in word list |
| The word is new in this game | 422 | Already guessed |

The message is returned as text in the `detail` field. If two submissions collide and break
a uniqueness rule, the second gets 409 with "Guess could not be saved, please try again".
Malformed requests, including an unsupported `word_length`, use FastAPI's standard 422
response.

## 1.8 Alternatives Considered

| Alternative | Why it was rejected |
|---|---|
| **Memory only, no database** | Games would be lost on restart. |
| **PostgreSQL** | Needs a second container. One local player does not need it. |
| **Words stored in SQLite** | The words never change while running, so a query per guess adds work with no benefit. |
| **Regex or list search for guesses** | Measured in the project container: regex 2,096 µs, list 451 µs, set 0.035 µs per check. |
| **One set of guesses per length** | No faster, and hides the difference between a wrong length and an unknown word. |
| **One combined word list** | Saves an estimated 0.7 MB of about 6 MB, and makes validation easier to get wrong. |
| **Storing the colors** | Duplicates data that can be calculated from the saved words. |
| **A separate record of used answers** | Duplicates `games`. An in-memory version would be lost on restart. |
| **Scoring in the browser** | The browser would need the answer, so the player could read it. |
| **Block lists checked while running** | Blocked words are left out of the two word files instead. |
| **Keeping the player in a game until it ends** | A stuck player would have to waste guesses to leave. |

## 1.9 Risks and Mitigations

| Risk | Mitigation |
|---|---|
| **The answer leaks through a response.** | One shared conversion step, and tests that check every endpoint during a game. |
| **Repeated letters are scored wrongly.** | Fixed test cases for repeated letters (section 2.4). |
| **Two submissions arrive together.** | Database uniqueness rules, and one transaction per guess. |
| **Other devices on the network can reach the API.** The current compose file publishes port 8000 on all network interfaces, and there is no sign-in. | Proposed: publish it on `127.0.0.1` only. |
| **The word lists contain an unsuitable or missing word.** They were cleaned with tags, pattern searches and samples, not read in full. | Edit the text files and restart the server. |
| **The table structure changes later.** There is no migration tool. | Accepted for a local project. Delete `wordle.db`, which erases saved games. |

**Accepted limits**

- `answers.txt` is in a public repository, so a player can read all possible answers, but
  not which one a game uses.
- A player can read the current answer by opening `wordle.db` on their own computer.
- The game list grows without limit. This is acceptable for one player.

## 1.10 Open Questions for the Owner

1. **Database library:** SQLModel, as drafted, or Python's built-in `sqlite3`? SQLModel adds
   a dependency and describes tables as Python classes. `sqlite3` adds none, but the SQL is
   written by hand.
2. **API details:** Are the paths, status codes and messages in section 1.7 acceptable?
3. **Long lists:** Should the API return every game and let the frontend show 12 at a time,
   as drafted, or return them in pages?
4. **Network access:** Should port 8000 be limited to this computer, as drafted?
5. **Restored words:** Is the list in section 2.2 right? It allows violent, historical,
   anatomical and medical words. Slurs, swear words, insults, and words for sexual acts or
   sexual violence stay blocked.

# Part 2: Implementation Plan

This plan follows the drafted answers to section 1.10. If the owner answers differently,
update it before work starts.

## 2.1 Files

| File | Change |
|---|---|
| `backend/words/guesses.txt` | Add the restored words |
| `backend/game_words.py` | New. Loads the word files, checks guesses, picks answers |
| `backend/scoring.py` | New. Calculates colors. No database or web code |
| `backend/database.py` | New. Tables, connection and table creation |
| `backend/main.py` | Add the four endpoints. Keep the CORS setup, `/` and `/health` |
| `backend/requirements.txt` | Add `sqlmodel`, `pytest` and `httpx` |
| `backend/tests/` | New. One test file each for words, scoring and the API |
| `docker-compose.yml` | Publish the port as `127.0.0.1:8000:8000` |
| `.gitignore` | Ignore `backend/wordle.db` |
| `README.md` | Describe the API and how to run the tests |

`httpx` is required by FastAPI's test client. The word module is not called `words.py`
to avoid confusion with the `words/` folder.

## 2.2 Phase 1: Restore Allowed Words

Add these 122 words to `guesses.txt`, keeping it in alphabetical order. Do not add them to
`answers.txt`: they can be guessed, but are never the secret word.

- **Violence and history (65):** abort, aborted, aborter, aborters, aborting, abortion, aborts, behead, beheaded, beheads, castrate, castrati, castrato, enslave, enslaved, enslaver, enslaves, genocide, gestapo, gestapos, homicide, lynch, lynched, lyncher, lynchers, lynches, lynching, massacre, murder, murdered, murderee, murderer, murders, mutilate, nazified, nazifies, nazify, nazis, pogrom, pogromed, pogroms, racism, racisms, racist, racists, sadism, sadisms, sadist, sadistic, sadists, slave, slaved, slaver, slavers, slavery, slaves, slaving, suicidal, suicide, suicided, suicides, torture, tortured, torturer, tortures
- **Anatomy and medicine (57):** clitoral, clitoric, clitoris, condom, condoms, enema, enemas, enemata, fecal, feces, foreskin, genital, genitals, herpes, labia, nipple, nippled, nipples, penes, penile, penis, penises, phalli, phallic, phallus, pubes, pubic, pubis, recta, rectal, rectally, rectum, rectums, scrota, scrotal, scrotum, scrotums, semen, semens, sperm, sperms, syphilis, testes, testicle, testis, urinate, urinated, urinates, vagina, vaginae, vaginal, vaginas, vulva, vulvae, vulval, vulvar, vulvas

**Done when:** `guesses.txt` has 75,101 unique words, `answers.txt` still has 12,387, and
every answer is in `guesses.txt`.

## 2.3 Phase 2: Word Loading

1. Add the three new packages to `requirements.txt` and rebuild the container.
2. Read both files at startup. A missing file must stop the server from starting.
3. Store guesses in one immutable set, and answers in a list for each length.
4. To pick an answer, take the length and the answers already used, with the time each was
   last used. Choose at random from the unused answers of that length. If none are left,
   choose the one whose most recent game is oldest.

**Tests:** both lists contain only lowercase words of 5 to 8 letters; every answer is an
allowed guess; a picked answer has the requested length; used answers are skipped; the
oldest is reused when all have been used.

## 2.4 Phase 3: Scoring

Scoring takes a guess and an answer of equal length and returns one color per letter:

1. Mark every exact position match green.
2. Count the answer's letters that were not matched.
3. Go through the other guess letters from left to right. If an unmatched copy of the letter
   remains, mark it yellow and reduce the count. Otherwise mark it gray.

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

1. Define the two tables from section 1.6, including both uniqueness rules.
2. Store the database at `backend/wordle.db`, located relative to the code and not to the
   folder the server is started from.
3. Create missing tables at startup. Do not change existing ones.
4. Give each request its own database session. Tests replace it with a temporary database,
   so they never touch `wordle.db`.

The compose file already shares `backend/` with the container, so the database file remains
when the container is replaced.

## 2.6 Phase 5: API

1. Add the shared conversion step described in section 1.5.
2. Add the four endpoints from section 1.7.
3. Update `docker-compose.yml`, `.gitignore` and `README.md`.

**Tests:**

- Creating a game works for 5, 6, 7, 8 and random. 4, 9 and other text are rejected.
- Each game has word length + 1 guesses.
- Each validation failure returns its code and message, and does not use a turn.
- Uppercase guesses and surrounding spaces are accepted.
- A correct guess wins, including on the last turn. Using every turn without one loses.
- A finished game rejects further guesses.
- `answer` is null in the create, list, load and guess responses during a game, and present
  after a win and after a loss.
- A second game of the same length gets a different answer.
- The list puts in-progress games first, and sorts each group newest first.
- A saved game can be loaded through a new database connection.

## 2.7 Verification and Commits

- Run the tests in the container with `docker compose exec backend python -m pytest`.
- After phase 5, rebuild the container, play one game through the API, restart the container
  and confirm the game is still there.
- Commit after each phase, once its tests pass. Phases 1 to 5 each leave the app working.
