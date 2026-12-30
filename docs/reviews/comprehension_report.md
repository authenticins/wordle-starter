# Stage 6: Comprehension Test

**Target:** `docs/designs/backend-design.md`, lines 1-217 and 218-321, at commit e6d4f87
**Reviewer:** `egm-comprehension`, no document standard
**Result:** 0 Blockers, 2 Major, 5 Nits. The reviewer could paraphrase every section.

## What this proposes

**Part 1 (lines 1-217).** Turn the FastAPI starter into a single-player Wordle backend with four endpoints: create a game, list games, load a game, submit a guess. Games have 5 to 8 letters (or a random length) and N+1 turns, and any number can be open at once. Games and guesses live in two SQLite tables; allowed guesses and possible answers are text files loaded at startup. Colors are recalculated on every response, and one shared conversion step nulls the answer until the game is won or lost. Invalid or repeated guesses cost no turn. New games avoid all earlier answers until a length is exhausted, then reuse the one used longest ago.

**Part 2 (lines 218-321).** Build it in five phases, committing after each: (1) add 122 previously excluded words to the guess list only, (2) load words and pick answers, (3) score guesses with a green pass and then a left-to-right yellow/gray pass, (4) create the SQLite tables and per-request sessions, (5) add the endpoints and update compose, .gitignore and README. Each phase has tests or a completion check, and a final manual check confirms a game survives a container restart.

## How the existing system works, per this document

The backend is a FastAPI app in one Docker container with only a greeting route and a health check. It has CORS setup, saves nothing, and has no game logic. Compose shares `backend/` with the container and publishes port 8000 on all interfaces. Two word files already exist in `backend/words/` and have been filtered to remove blocked words. That last sentence had to be pieced together from lines 187, 198, 216 and 226; see finding 1.

## Findings

### 1. 🟡 Major: "Blocked word" and "restored words" are never explained

- **Scope:** lines 60, 187, 198, 216, 226 and section 2.2 (lines 240-250)
- **Rationale:** The document never says that the word files already exist, that words were
  deliberately removed from them, or that section 2.2 reverses part of that. "Tags" on line
  198 is unexplained. `backend/words/README.md` does not mention the filtering either, so a
  new reader cannot tell what "restore" restores from.
- **To close it:** Add two or three sentences to section 1.1 or 1.5: the files exist,
  offensive words were removed, "blocked" means absent from `guesses.txt`, and section 2.2
  puts 122 back.

### 2. 🟡 Major: The database could be committed to git

- **Scope:** lines 289, 300 and 321
- **Rationale:** Phase 4 creates `backend/wordle.db` when the app runs, but the ignore rule
  arrives in phase 5, and line 321 says to commit after each phase. The current `.gitignore`
  has no matching rule.
- **To close it:** Move the `.gitignore` change to phase 4.

### 3. 🟢 Nit: Creating a game is never described end to end

- **Scope:** lines 83-88, 256-258 and 299
- **Rationale:** Guess handling has numbered steps, but creation does not. The reader must
  infer that the create endpoint supplies the used answers, and that "used" means when the
  game was created, not when it finished.

### 4. 🟢 Nit: Not every decision is marked, although the document says so

- **Scope:** lines 8-9, against line 70, sections 1.2-1.3, lines 201-206 and Part 2
- **Rationale:** A reader cannot tell whether unmarked items are agreed or open. One sentence
  stating the default would fix it.

### 5. 🟢 Nit: The rules for choosing answers are missing

- **Scope:** lines 78-81 and 28-30
- **Rationale:** The project README says answers are never plural. The answer list also has no
  regular "-ed" past tenses. The design mentions neither, although line 198 tells the
  maintainer to edit the files by hand. Stage 5 raised the plural part as N5.

### 6. 🟢 Nit: Refers to a home screen design that is not linked

- **Scope:** lines 151 and 154
- **Rationale:** The frontend is described as a later design, yet these lines cite decisions
  from it. Say they are recorded only here, or link the source. Overlaps with Stage 5 N4.

### 7. 🟢 Nit: The test command assumes a running container

- **Scope:** line 318
- **Rationale:** `docker compose exec` works only if the backend is already up. This is not
  stated.

## Checked, no finding

- The word counts match the files. The two restored groups have 65 and 57 words, and a pattern
  search found none of them in either file.
- The repeated-letter scoring examples match the algorithm.
- The descriptions of `main.py`, the compose volume and the port match those files.
