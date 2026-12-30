# Stage 9: Implementation Readiness Test (Round 1)

**Target:** `docs/designs/backend-design.md`, lines 218-321, at commit e6d4f87
**Result:** Not ready yet. 0 Blockers, 6 Major, 17 Nits after merging duplicates. Both plan
reviewers say the gaps need added detail, not a redesign.

| Reviewer | Status | Raw findings |
|---|---|---|
| `egm-implementation-readiness` | Completed | 0 Blockers, 3 Major, 7 Nits |
| `egm-codebase-details` | Completed | 0 Blockers, 6 Major, 7 Nits |
| `egm-style` | Completed | 0 Blockers, 0 Major, 8 Nits |

IDs follow `<reviewer>-<round>-<number>`: `ready` is implementation-readiness and `code` is
codebase-details. Numbers follow each reviewer's own order, Majors first.

## 🔴 Blocker

None.

## 🟡 Major

### 1. Tests could open the real database

- **IDs:** ready-1-1, code-1-3. **Scope:** lines 289-291, 232, 302-314
- **Problem:** The plan promises tests never touch `wordle.db`, but only replaces the session
  used by each request. Tables are created at startup, so starting the app in a test can still
  open the real file. The plan also does not say whether the test database is a file or in
  memory, where shared test setup lives, or how a test learns the hidden answer.
- **Suggestion:** Name the replacement method, point table creation at the test database, and
  use one temporary file per test.

### 2. Startup work and some code have no assigned place

- **IDs:** code-1-4, ready-1-1 in part. **Scope:** lines 224-235, 254, 289, 298
- **Problem:** "At startup" could mean when Python imports the file or when FastAPI starts. The
  `main.py` row does not mention startup. No file is named for the shared conversion step or the
  request and response models.
- **Suggestion:** Name the startup method, and assign each piece to a file.

### 3. The time format is not specified

- **IDs:** ready-1-2, code-1-5. **Scope:** lines 286, 298, with 111 and 146
- **Problem:** SQLite drops the UTC marker, so a browser would read the time as local. No listed
  test would catch it. Stage 7 raised this as a Nit (design-1-6).
- **Suggestion:** State how times are stored and returned, and add a test.

### 4. Phase 4 has no tests, and a collision is never tested

- **IDs:** ready-1-3, code-1-2. **Scope:** lines 284-294, 232, 302-314, 321
- **Problem:** The plan commits each phase "once its tests pass", but phase 4 lists none. Nothing
  tests the uniqueness rules or the 409 message for a collision.
- **Suggestion:** Test that missing tables are created, that existing data survives a second
  startup, that duplicates are rejected, and that a collision returns the 409 without using a turn.

### 5. The database could be committed to git

- **IDs:** code-1-1. **Scope:** lines 284-294, 300, 321
- **Problem:** The database appears in phase 4, but the ignore rule comes in phase 5. Adding the
  rule later does not remove a file already committed. Also raised in Stage 6 (2).
- **Suggestion:** Move the `.gitignore` change to phase 4.

### 6. The result for a malformed game ID is ambiguous

- **IDs:** code-1-6. **Scope:** line 299, with 106, 163 and 171
- **Problem:** `/games/abc` gives 404 if the ID is treated as text, or 422 if treated as a UUID.
  Stage 7 raised this as a Nit (design-1-8).
- **Suggestion:** Treat it as text, return 404, and add a test.

## 🟢 Nit

| # | IDs | Scope | Problem | Suggestion |
|---|---|---|---|---|
| 7 | ready-1-4 | Lines 227-230, 256-258, 266 | Functions have no names or inputs and outputs. | Add a short list. |
| 8 | ready-1-5, code-1-9 | Line 286 | It is unclear which column rules the database enforces, including links between tables. | State which ones. |
| 9 | ready-1-6 | Lines 254, 260-262 | A missing word file has no test. With auto-reload on, the container can look healthy after the app fails. | Define failure as "serves no requests", and test the loader. |
| 10 | ready-1-7 | Line 304 | It is unclear whether `"5"` as text is accepted. | State it and test it. |
| 11 | ready-1-8, code-1-8 | Lines 231, 253 | New packages have no version style. | Use minimum versions, like the existing ones. |
| 12 | ready-1-9, code-1-13 | Lines 235, 300 | The README edits are vague, and its folder diagram will be out of date. | List the edits. |
| 13 | ready-1-10 | Lines 220, 63, 100 | The plan depends on two items still marked Proposed. | Ask the owner to confirm them. |
| 14 | code-1-7 | Lines 224-235 | Edits are not labeled as create or modify, and test files are not named. | Label them and name the files. |
| 15 | code-1-10 | Lines 287-294 | Rebuilding copies `wordle.db` into the Docker image. | Add a `.dockerignore`, or accept it. |
| 16 | code-1-11 | Lines 248-249 | Phase 1 gives counts but no way to check them. | Name the check. |
| 17 | code-1-12 | Lines 253, 318-319 | Rebuild commands are missing. A plain restart does not apply a new port or package. | Name `docker compose up -d --build`. |
| 18 | style-1-1, style-1-2 | Line 220, Part 2 | The opening line adds nothing, and Part 2 has no approval status. | Replace it with the status of Part 2. |
| 19 | style-1-3, style-1-4 | Lines 256-262 | The reuse rule is worded three ways. | Use "used longest ago", if the rule stays. |
| 20 | style-1-5 | Lines 269-271 | The count reads as one total, but each letter needs its own. | "Count the unmatched copies of each letter." |
| 21 | style-1-6 | Lines 290-291 | "Replace it" refers to the wrong thing. | "Tests use a session connected to a temporary database." |
| 22 | style-1-7 | Lines 304, 308 | Two test descriptions are compressed. | Reword both. |
| 23 | style-1-8 | Line 321 | "Working" has no measure. | "The server starts and `/health` responds." |

## Checked, no finding

- All six scoring examples match the algorithm.
- The plan describes the existing code, compose file and test command accurately.
- The word counts match.
- Reviewers could not confirm that both word files are sorted and unique, or that every answer
  is an allowed guess. The orchestrating session checked all three with a script.
