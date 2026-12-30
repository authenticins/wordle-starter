# Goldfish Annotated Review Report

**Target:** `docs/designs/backend-design.md` (full file, at commit e6d4f87)

**Status:** resolved. The owner accepted all 21 proposed fixes, and they have been applied. 8 declined, 0 contested, 0 escalated.

Links to line numbers refer to the document before the fixes were applied.

This merges the findings from Stages 5 to 9. High, Medium and Low mean Blocker, Major and Nit.
Where stages disagreed on severity, the higher one is used. No finding is High.

**Issues 1, 13 and 14 change or confirm design decisions.** Accepting everything approves them too.

## Prioritized Findings & AI Suggestions

### Issue 1: Reusing the oldest answer - Severity: Medium

*   **Reviewer and source:** egm-zoom-out, egm-style, egm-design (Stage 5 M1, Stage 7 #3, Stage 8 Z4, Stage 9 #19)
*   **Affected Scope:** [Line 39](../designs/backend-design.md#L39), [Lines 61-62](../designs/backend-design.md#L61-L62), [Lines 256-258](../designs/backend-design.md#L256-L258), [Lines 261-262](../designs/backend-design.md#L261-L262) (1.2, 1.4, 2.3)
*   **Discrepancy Description:** The rule runs only after at least 2,002 games of one length, line 61 says "never" while line 62 gives an exception, and the rule can bring back a word since removed from `answers.txt`.
*   **Rationale:** It needs last-used times, an ordering rule and its own test for a case that is very unlikely to happen.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** **Changes a decision the owner approved.** Answers still never repeat until a length runs out. After that, a random choice is simpler and only uses words still in the file.
*   ***Proposed Edit:***
    *   1.4: replace both rows with one: "A new game uses an answer from an earlier game, open or completed, only when every answer of that length has been used. It then picks at random from all of them."
    *   2.3 step 4: "To pick an answer, take the length and the set of answers already used. Choose at random from the unused answers of that length, or from all of them if none are left."
    *   2.3 tests: replace "the oldest is reused when all have been used" with "an answer is still returned when all have been used".

### Issue 2: Tests could open the real database - Severity: Medium

*   **Reviewer and source:** egm-implementation-readiness, egm-codebase-details (Stage 9 #1, #21)
*   **Affected Scope:** [Lines 289-291](../designs/backend-design.md#L289-L291), [Line 232](../designs/backend-design.md#L232), [Lines 302-314](../designs/backend-design.md#L302-L314) (2.5, 2.6)
*   **Discrepancy Description:** Only the session for each request is replaced. Tables are created at startup, so a test that starts the app can still open `wordle.db`. The test database type, shared setup and access to hidden answers are also undecided.
*   **Rationale:** The plan promises tests never touch `wordle.db`, but does not say how.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** FastAPI's test client runs startup code only when used as a context manager, so not using it that way keeps the real file closed.
*   ***Proposed Edit:***
    *   2.5 step 4: "Give each request its own session through a FastAPI dependency. Tests override that dependency with a session on a temporary database file, one per test, and create its tables themselves. They use the test client without starting the app's lifespan, so `wordle.db` is never opened. The shared setup is in `backend/tests/conftest.py`."
    *   2.6: "Tests that need a known answer save a game with that answer directly in the temporary database."

### Issue 3: Startup work and shared code have no assigned place - Severity: Medium

*   **Reviewer and source:** egm-codebase-details, egm-implementation-readiness (Stage 9 #2, #7, #14)
*   **Affected Scope:** [Lines 224-235](../designs/backend-design.md#L224-L235), [Line 254](../designs/backend-design.md#L254), [Line 289](../designs/backend-design.md#L289), [Line 298](../designs/backend-design.md#L298) (2.1, 2.3, 2.5)
*   **Discrepancy Description:** "At startup" is ambiguous, and no file is named for the conversion step or the request and response models. Functions have no stated inputs or outputs, and test files are not named.
*   **Rationale:** The implementer would have to make these choices.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Loading words on import means a missing file stops the app before it serves anything. Table creation belongs in FastAPI's lifespan handler, so that tests can avoid it.
*   ***Proposed Edit:***
    *   2.1: add a Create or Modify label to each row, and add `backend/schemas.py` (Create): request and response models, and the shared conversion step.
    *   2.1: `game_words.py` loads both files when imported, checks whether a word is an allowed guess, and returns an answer for a length and a set of used answers. `scoring.py` takes a guess and an answer and returns a list of colors. `database.py` holds the tables, table creation, the session dependency and saving a guess. `main.py` holds the lifespan handler, the endpoints and the validation order.
    *   2.1: name the test files `conftest.py`, `test_game_words.py`, `test_scoring.py`, `test_database.py` and `test_api.py`.

### Issue 4: Phase 4 has no tests, and a collision is never tested - Severity: Medium

*   **Reviewer and source:** egm-implementation-readiness, egm-codebase-details (Stage 9 #4)
*   **Affected Scope:** [Lines 284-294](../designs/backend-design.md#L284-L294), [Lines 302-314](../designs/backend-design.md#L302-L314), [Line 321](../designs/backend-design.md#L321) (2.5, 2.6)
*   **Discrepancy Description:** The plan commits each phase once its tests pass, but phase 4 lists none. The 409 collision response is untested.
*   **Rationale:** The uniqueness rule is the stated protection against simultaneous guesses.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Valid. The tests are small.
*   ***Proposed Edit:***
    *   2.5, new tests: "missing tables are created; creating tables a second time keeps existing data; a second guess with the same number in the same game is rejected."
    *   2.6, new test: "when saving a guess reports a collision, the response is 409 with its message and no turn is used. The test replaces the save step with one that reports a collision."

### Issue 5: The time format is not specified - Severity: Medium

*   **Reviewer and source:** egm-design, egm-implementation-readiness, egm-codebase-details (Stage 7 #9, Stage 9 #3)
*   **Affected Scope:** [Line 111](../designs/backend-design.md#L111), [Line 146](../designs/backend-design.md#L146), [Line 286](../designs/backend-design.md#L286), [Line 298](../designs/backend-design.md#L298) (1.6, 1.7, 2.6)
*   **Discrepancy Description:** SQLite drops the UTC marker, so a browser would read the time as local.
*   **Rationale:** The frontend would show wrong times, and no test would catch it.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Valid. It takes about one line in the conversion step.
*   ***Proposed Edit:***
    *   Line 146: "ISO 8601, in UTC, ending in `Z`".
    *   2.6 step 1: "The conversion step adds the UTC marker to `created_at`."
    *   2.6 tests: "`created_at` ends in `Z`."

### Issue 6: The database could be committed to git - Severity: Medium

*   **Reviewer and source:** egm-comprehension, egm-codebase-details (Stage 6 #2, Stage 9 #5)
*   **Affected Scope:** [Line 289](../designs/backend-design.md#L289), [Line 300](../designs/backend-design.md#L300), [Line 321](../designs/backend-design.md#L321) (2.5, 2.6)
*   **Discrepancy Description:** Phase 4 creates the database, but the ignore rule comes in phase 5.
*   **Rationale:** Adding the rule later does not remove a committed file.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Valid.
*   ***Proposed Edit:***
    *   Move the `.gitignore` change from phase 5 step 3 to phase 4 step 1.

### Issue 7: Unknown and malformed game IDs - Severity: Medium

*   **Reviewer and source:** egm-design, egm-codebase-details (Stage 7 #11, Stage 9 #6)
*   **Affected Scope:** [Lines 131-136](../designs/backend-design.md#L131-L136), [Line 163](../designs/backend-design.md#L163), [Line 299](../designs/backend-design.md#L299) (1.7, 2.6)
*   **Discrepancy Description:** The 404 is listed only for guesses, and a malformed ID could give 404 or 422.
*   **Rationale:** The implementer would choose visible behavior.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Treating the ID as text is the simplest option.
*   ***Proposed Edit:***
    *   1.7: "Loading a game or submitting a guess with an unknown ID returns 404. IDs are treated as text, so a malformed ID is also not found."
    *   2.6 tests: add an unknown ID and a malformed ID for both endpoints.

### Issue 8: A removed word can make a game impossible to win - Severity: Medium

*   **Reviewer and source:** egm-design (Stage 7 #1, Stage 8 Z5)
*   **Affected Scope:** [Line 198](../designs/backend-design.md#L198) (1.9)
*   **Discrepancy Description:** If a word is deleted from the text files while it is the answer to an open game, the right guess is rejected.
*   **Rationale:** The document's own advice causes this.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** The Stage 8 version needs no code.
*   ***Proposed Edit:***
    *   Line 198 mitigation: "To stop a word being an answer, remove it from `answers.txt` only. It can still be guessed. To ban it completely, remove it from both files. After either edit, run the tests and restart the server."
    *   Accepted limits: "An open game cannot be won if its answer is removed from `guesses.txt`."

### Issue 9: Two error formats - Severity: Medium

*   **Reviewer and source:** egm-design (Stage 7 #2)
*   **Affected Scope:** [Lines 169-172](../designs/backend-design.md#L169-L172) (1.7)
*   **Discrepancy Description:** Game-rule errors have text in `detail`, while FastAPI's own errors have a list.
*   **Rationale:** The later frontend relies on this section.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** One added phrase is enough. A custom error handler is not worth it.
*   ***Proposed Edit:***
    *   Line 171: "use FastAPI's standard 422 response, whose `detail` is a list, not text."

### Issue 10: "Blocked" and "restored" words are not explained - Severity: Medium

*   **Reviewer and source:** egm-comprehension, egm-structural, egm-design, egm-zoom-out (Stage 5 N5, Stage 6 #1 and #5, Stage 7 #6)
*   **Affected Scope:** [Line 60](../designs/backend-design.md#L60), [Lines 78-81](../designs/backend-design.md#L78-L81), [Line 187](../designs/backend-design.md#L187), [Line 198](../designs/backend-design.md#L198), [Line 216](../designs/backend-design.md#L216) (1.4, 1.5)
*   **Discrepancy Description:** The document never says that words were removed from the lists. It also omits the no-plurals rule.
*   **Rationale:** Four reviewers could not find the explanation.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** The document is missing context.
*   ***Proposed Edit:***
    *   1.5, Word data: name both files, `guesses.txt` and `answers.txt`, then add: "Slurs and explicit or distressing words were removed from both when they were created, so a blocked word is one that is missing from `guesses.txt`. Section 2.2 puts 122 of them back as guesses only. Answers are common words, with no plurals (a project README rule) and no regular \"-ed\" past tenses."

### Issue 11: Not every decision is marked - Severity: Medium

*   **Reviewer and source:** egm-style, egm-structural, egm-comprehension (Stage 6 #4, Stage 7 #4, Stage 9 #18)
*   **Affected Scope:** [Lines 8-9](../designs/backend-design.md#L8-L9), [Line 220](../designs/backend-design.md#L220) (Introduction, Part 2)
*   **Discrepancy Description:** Many items have no Approved or Proposed mark, including all of Part 2.
*   **Rationale:** A reader cannot tell what is agreed.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** One default sentence is shorter than marking everything. It is true only if the owner approves this report.
*   ***Proposed Edit:***
    *   Lines 8-10: "Decisions the owner made individually are marked **Approved**. Everything else was approved with the document as a whole after its review."
    *   Line 220: delete "This plan follows the decisions in Part 1."

### Issue 12: Speed and size figures have no context - Severity: Medium

*   **Reviewer and source:** egm-style, egm-design, egm-zoom-out (Stage 5 N3 in part, Stage 7 #5 and #13, Stage 8 Z3)
*   **Affected Scope:** [Lines 181-183](../designs/backend-design.md#L181-L183) (1.8)
*   **Discrepancy Description:** The figures cannot be verified, and three rows cover one small choice.
*   **Rationale:** The reason given for rejecting sets per length is also wrong, because length is checked first.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Merging the rows settles all of these.
*   ***Proposed Edit:***
    *   Replace the three rows with one: "**Other ways to hold the words** (regex, list search, a set per length, one combined list)" and "Slower, or more complex with no useful gain."

### Issue 13: Simpler tables - Severity: Low

*   **Reviewer and source:** egm-zoom-out (Stage 5 N1, Stage 8 Z1 and Z2)
*   **Affected Scope:** [Line 109](../designs/backend-design.md#L109), [Line 117](../designs/backend-design.md#L117), [Lines 122-123](../designs/backend-design.md#L122-L123), [Line 286](../designs/backend-design.md#L286) (1.6)
*   **Discrepancy Description:** `max_guesses` is always `word_length` + 1. `guesses.id` is unused. The `game_id` with `word` rule adds no protection.
*   **Rationale:** There is no migration tool, so this should be settled before phase 4.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** **Needs the owner's agreement.** The API still returns `max_guesses`.
*   ***Proposed Edit:***
    *   `games`: remove `max_guesses`, and calculate it in the conversion step.
    *   `guesses`: remove `id`, make `game_id` with `guess_number` the primary key, and remove both separate uniqueness rules.
    *   Line 125 and lines 122-123: replace with "The primary key stops two submissions from saving the same turn."

### Issue 14: Two items are still Proposed - Severity: Low

*   **Reviewer and source:** egm-design, egm-implementation-readiness (Stage 7 #14, Stage 9 #13)
*   **Affected Scope:** [Line 63](../designs/backend-design.md#L63), [Line 100](../designs/backend-design.md#L100) (1.4, 1.6)
*   **Discrepancy Description:** Equal odds for random lengths and the exact column types are unconfirmed.
*   **Rationale:** The plan depends on both.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** **Needs the owner's agreement.**
*   ***Proposed Edit:***
    *   Mark both as Approved, with the tables as changed by the finding above.

### Issue 15: Which column rules the database enforces - Severity: Low

*   **Reviewer and source:** egm-implementation-readiness, egm-codebase-details (Stage 9 #8)
*   **Affected Scope:** [Line 286](../designs/backend-design.md#L286) (1.6)
*   **Discrepancy Description:** It is unclear whether SQLite or the application enforces the limits.
*   **Rationale:** SQLite does not enforce links between tables by default.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Stating it takes one sentence.
*   ***Proposed Edit:***
    *   1.6: "The database enforces required values and primary keys. The application enforces the allowed lengths, the status values and the link to `games`."

### Issue 16: Creating a game is not described - Severity: Low

*   **Reviewer and source:** egm-comprehension (Stage 6 #3)
*   **Affected Scope:** [Lines 83-88](../designs/backend-design.md#L83-L88) (1.5)
*   **Discrepancy Description:** Guess handling has steps, but creation does not.
*   **Rationale:** The reader must infer where used answers come from.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Valid.
*   ***Proposed Edit:***
    *   1.5, before the guess steps: "**Creating a game:** choose the length, look up the answers of that length already in `games`, pick a new one, save the game and return it."

### Issue 17: Decisions are recorded twice - Severity: Low

*   **Reviewer and source:** egm-zoom-out (Stage 5 N6)
*   **Affected Scope:** [Lines 208-216](../designs/backend-design.md#L208-L216) (1.10)
*   **Discrepancy Description:** Section 1.10 repeats markers found elsewhere.
*   **Rationale:** A change needs two edits.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** The Stage 8 version keeps the two facts recorded only there.
*   ***Proposed Edit:***
    *   1.8: add a row, "**Python's built-in `sqlite3`**" and "Adds no dependency, but the SQL is written by hand. SQLModel describes tables as Python classes."
    *   2.2: add "Slurs, swear words, insults, and words for sexual acts or sexual violence stay blocked."
    *   Delete section 1.10.

### Issue 18: The word list inside the design - Severity: Low

*   **Reviewer and source:** egm-zoom-out (Stage 5 N2)
*   **Affected Scope:** [Lines 240-249](../designs/backend-design.md#L240-L249) (2.2)
*   **Discrepancy Description:** 122 words interrupt the plan and will duplicate `guesses.txt`.
*   **Rationale:** It is data, not design.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Phase 1 needs the list until it is done.
*   ***Proposed Edit:***
    *   2.2: "In the phase 1 commit, replace this list with its two group names and counts."

### Issue 19: Frontend details in the API section - Severity: Low

*   **Reviewer and source:** egm-zoom-out, egm-comprehension (Stage 5 N4, Stage 6 #6)
*   **Affected Scope:** [Lines 151-156](../designs/backend-design.md#L151-L156) (1.7)
*   **Discrepancy Description:** The frontend is out of scope.
*   **Rationale:** No frontend design exists to hold these yet.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Shortening keeps the approved decisions.
*   ***Proposed Edit:***
    *   Replace lines 151-156 with: "The list returns every game. The planned frontend shows 12 completed games at a time and labels won and lost games \"Completed\". The API returns `won` or `lost` because the README requires the player to see which happened."

### Issue 20: Small gaps in the build steps - Severity: Low

*   **Reviewer and source:** egm-implementation-readiness, egm-codebase-details, egm-comprehension (Stage 6 #7, Stage 9 #9 to #12, #16, #17)
*   **Affected Scope:** [Line 235](../designs/backend-design.md#L235), [Lines 248-249](../designs/backend-design.md#L248-L249), [Lines 253-254](../designs/backend-design.md#L253-L254), [Line 300](../designs/backend-design.md#L300), [Line 304](../designs/backend-design.md#L304), [Lines 318-321](../designs/backend-design.md#L318-L321) (2.1 to 2.7)
*   **Discrepancy Description:** Missing: a test for absent word files, whether `"5"` as text is accepted, version style, the README edits, a phase 1 check, and rebuild commands.
*   **Rationale:** Each leaves a small choice open.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Each fix is one line.
*   ***Proposed Edit:***
    *   2.2: "Check the counts, order and duplicates with a one-off script, which is not committed."
    *   2.3 step 1: "Use minimum versions, like the existing entries, set to the release installed during this phase. Rebuild with `docker compose up -d --build`."
    *   2.3 tests: "loading from a folder without the files raises an error."
    *   2.6 tests: "`\"5\"` as text is rejected."
    *   2.6 step 3: "In the README, update the project structure diagram, list the four endpoints and add the test command."
    *   2.7: "With the backend running" before the test command.

### Issue 21: Unclear wording - Severity: Low

*   **Reviewer and source:** egm-style (Stage 7 #17, #20, #21, Stage 9 #20, #22, #23)
*   **Affected Scope:** [Line 26](../designs/backend-design.md#L26), [Line 187](../designs/backend-design.md#L187), [Lines 269-271](../designs/backend-design.md#L269-L271), [Line 304](../designs/backend-design.md#L304), [Line 308](../designs/backend-design.md#L308), [Line 321](../designs/backend-design.md#L321) (1.1, 1.8, 2.4, 2.6, 2.7)
*   **Discrepancy Description:** Several phrases need rereading.
*   **Rationale:** The scoring count is the most important: it reads as one total.
*   ***AI Suggestion:*** PROPOSE FIX
*   ***Justification:*** Direct replacements.
*   ***Proposed Edit:***
    *   Line 26: "or every copy of it is already matched to another letter of the guess".
    *   Line 187: "Unnecessary: blocked words are already left out of both files."
    *   Line 269: "Count the unmatched copies of each letter in the answer." Line 271: "reduce that letter's count".
    *   Line 304: "4, 9 and any text except `\"random\"` are rejected."
    *   Line 308: "Using every turn without a correct guess loses."
    *   Line 321: "After each phase, the server starts and `/health` responds."

### Issue 22: Two games created at the same moment - Severity: Low

*   **Reviewer and source:** egm-design (Stage 7 #7)
*   **Affected Scope:** [Line 61](../designs/backend-design.md#L61), [Line 125](../designs/backend-design.md#L125), [Line 196](../designs/backend-design.md#L196) (1.4, 1.9)
*   **Discrepancy Description:** Both could get the same answer.
*   **Rationale:** Low impact.
*   ***AI Suggestion:*** DECLINE
*   ***Justification:*** Very unlikely with one player, and the result is only a repeated word.

### Issue 23: Misleading message after a double-click - Severity: Low

*   **Reviewer and source:** egm-design (Stage 7 #8)
*   **Affected Scope:** [Lines 169-170](../designs/backend-design.md#L169-L170) (1.7)
*   **Discrepancy Description:** The message says the guess was not saved, although the first click saved it.
*   **Rationale:** Low impact.
*   ***AI Suggestion:*** DECLINE
*   ***Justification:*** The frontend can block a second submission while the first is pending. Carry this to the frontend design.

### Issue 24: Turning on enforcement of links between tables - Severity: Low

*   **Reviewer and source:** egm-design, egm-codebase-details (Stage 7 #10)
*   **Affected Scope:** [Line 118](../designs/backend-design.md#L118) (1.6)
*   **Discrepancy Description:** SQLite ignores them by default.
*   **Rationale:** Low impact.
*   ***AI Suggestion:*** DECLINE
*   ***Justification:*** The API never deletes games and always loads the game first. The column-rules finding above records this.

### Issue 25: Size estimate and loading guesses together - Severity: Low

*   **Reviewer and source:** egm-design (Stage 7 #12)
*   **Affected Scope:** [Line 138](../designs/backend-design.md#L138), [Lines 151-152](../designs/backend-design.md#L151-L152), [Line 206](../designs/backend-design.md#L206) (1.7)
*   **Discrepancy Description:** "Acceptable for one player" has no figure.
*   **Rationale:** Low impact.
*   ***AI Suggestion:*** DECLINE
*   ***Justification:*** An optimization with no measured problem.

### Issue 26: Heading levels - Severity: Low

*   **Reviewer and source:** egm-structural (Stage 7 #15)
*   **Affected Scope:** [Line 1](../designs/backend-design.md#L1), [Line 12](../designs/backend-design.md#L12), [Line 218](../designs/backend-design.md#L218) (Whole document)
*   **Discrepancy Description:** The parts are at the same level as the title.
*   **Rationale:** Low impact.
*   ***AI Suggestion:*** DECLINE
*   ***Justification:*** Changes many lines with no gain in clarity.

### Issue 27: Reasons, state terms and repeated facts - Severity: Low

*   **Reviewer and source:** egm-style (Stage 7 #16, #18, #19)
*   **Affected Scope:** [Lines 38-206](../designs/backend-design.md#L38-L206) (Part 1)
*   **Discrepancy Description:** Some wording is inconsistent or repeated.
*   **Rationale:** Low impact.
*   ***AI Suggestion:*** DECLINE
*   ***Justification:*** Polish. Fix only in lines already being edited.

### Issue 28: Shortening the scoring steps - Severity: Low

*   **Reviewer and source:** egm-zoom-out (Stage 5 N3 in part)
*   **Affected Scope:** [Lines 268-271](../designs/backend-design.md#L268-L271) (2.4)
*   **Discrepancy Description:** The steps are close to pseudocode.
*   **Rationale:** Low impact.
*   ***AI Suggestion:*** DECLINE
*   ***Justification:*** Repeated letters are the riskiest logic, and Stage 8 agreed to keep them.

### Issue 29: Database copied into the Docker image - Severity: Low

*   **Reviewer and source:** egm-codebase-details (Stage 9 #15)
*   **Affected Scope:** [Lines 287-294](../designs/backend-design.md#L287-L294) (2.5)
*   **Discrepancy Description:** Rebuilding includes `wordle.db` in the image.
*   **Rationale:** Low impact.
*   ***AI Suggestion:*** DECLINE
*   ***Justification:*** The image is built and used only on this computer.
