# Stage 7: Critic Review (Round 1)

**Target:** `docs/designs/backend-design.md`, lines 1-217, at commit e6d4f87
**Result:** 0 Blockers, 5 Major, 16 Nits after merging duplicates.

| Reviewer | Status | Raw findings |
|---|---|---|
| `egm-design` | Completed | 0 Blockers, 2 Major, 10 Nits |
| `egm-structural` | Completed | 0 Blockers, 0 Major, 3 Nits |
| `egm-style` | Completed | 0 Blockers, 3 Major, 7 Nits |

Where reviewers disagreed on severity, the higher one is used. IDs follow
`<reviewer>-<round>-<number>`.

## 🔴 Blocker

None.

## 🟡 Major

### 1. Removing a word from the files can make a saved game impossible to win

- **IDs:** design-1-1. **Scope:** line 198, with lines 78-81 and 158-167
- **Problem:** The document says to fix an unsuitable word by editing the text files. If that
  word is the answer to an open game, the correct guess is rejected as "Not in word list".
  With no way to give up or delete a game, the player can only lose it or leave it open.
- **Suggestion:** Always accept a guess that equals the game's saved answer, or record this
  as an accepted limit.

### 2. Two error formats share one status code

- **IDs:** design-1-2. **Scope:** lines 161-172
- **Problem:** Game-rule errors return `detail` as text. FastAPI's own 422 errors return
  `detail` as a list. Line 169 reads as if it is always text, so a frontend that displays
  `detail` directly would break on the second format.
- **Suggestion:** Describe both formats, or convert FastAPI's errors to text. Describing both
  is the smaller change, because the status codes are Approved.

### 3. "Never" is contradicted by the next rule

- **IDs:** style-1-1 (Major), design-1-3 (Nit). **Scope:** lines 39, 61-62
- **Problem:** Line 61 says an earlier answer is never used. Line 62 says when it is. "Used
  longest ago" is also undefined.
- **Suggestion:** Write "unless every answer of that length has been used", and define the
  order by `created_at`. Stage 5 M1 questions whether the rule on line 62 is needed at all.

### 4. Not every decision is marked, although the document says so

- **IDs:** style-1-2 (Major), structural-1-1 (Nit). **Scope:** lines 8-9, 43-48, 70-76, 83-88,
  138-148, 154-172, 194-206
- **Problem:** A reader cannot tell whether unmarked items are agreed or open. This includes
  the order of checks and converting guesses to lowercase. Also raised in Stage 6 (4).
- **Suggestion:** Mark them, or state what an unmarked item means.

### 5. Performance and size figures have no context

- **IDs:** style-1-3 (Major), design-1-10 in part (Nit). **Scope:** lines 181 and 183
- **Problem:** The timings do not give the list size, method, or mix of valid and invalid
  words. Line 183 does not say whether the 0.7 MB is memory or disk. Stage 5 N3 suggested
  dropping the timings.
- **Suggestion:** Add the conditions, or state only the relative result.

## 🟢 Nit

| # | IDs | Scope | Problem | Suggestion |
|---|---|---|---|---|
| 6 | design-1-11, structural-1-3 | Lines 60, 187, 198, 216; section 1.4 | "Blocked" and "restored" words are not explained, and the no-plurals rule is missing. Stage 6 rated the first part Major. | Explain the filtering, and add the no-plurals rule. |
| 7 | design-1-4 | Lines 61, 125, 196 | Two games created at the same moment could get the same answer. | Record as an accepted limit. |
| 8 | design-1-5 | Lines 169-170 | After a double-click, the message says the guess was not saved, although the first click saved it. | Tell the frontend to reload the game after a 409. |
| 9 | design-1-6 | Lines 111, 146 | The time format is not specified. SQLite can return UTC without an offset, which JavaScript reads as local time. | Specify ISO 8601 with a UTC suffix. |
| 10 | design-1-7 | Line 118 | SQLite does not enforce links between tables by default. | Turn enforcement on, or say the link is informational. |
| 11 | design-1-8 | Lines 131-136, 158-163 | Loading an unknown or malformed game ID has no stated error. | Return 404 "Game not found" from both endpoints. |
| 12 | design-1-9 | Lines 138, 151-152, 206 | "Acceptable for one player" has no figure, and guesses could be loaded one game at a time. | Add an estimate, and load guesses together. |
| 13 | design-1-10 in part | Line 182 | Sets per length would not hide the difference between errors, because length is checked first. | Reject them for adding structure with no speed gain. |
| 14 | design-1-12 | Lines 8-10, 63, 100, 208 | Two items are still Proposed, but section 1.10 lists only resolved questions. | Confirm them, or list them as open. |
| 15 | structural-1-2 | Lines 1, 12, 218 | The parts sit at the same heading level as the title. | Optional: move headings down one level. |
| 16 | style-1-4 | Lines 180, 183, 188 | Some reasons are judgments, not consequences. | State the concrete result. |
| 17 | style-1-5 | Line 187 | The reason column says what is done instead, not why. | "Unnecessary: blocked words are already left out." |
| 18 | style-1-6 | Lines 38-164 | Several terms describe the same game state. | Use "in progress" and "completed" in prose. |
| 19 | style-1-7, style-1-10 | Lines 125, 150-152 and others | Some facts and approval tags are repeated. | Remove line 125, and use one tag per paragraph. |
| 20 | style-1-8 | Lines 75, 78 | The two word files are not named where they are introduced. | Name both on line 75. |
| 21 | style-1-9 | Line 26 | "Accounted for" does not say what accounts for a copy of a letter. | "Already matched to another letter of the guess." |

The design reviewer's nits are numbered design-1-3 to design-1-12 here, in its order N1 to N10.

## Checked, no finding

- Every area the feature specification standard names is present.
- All links and section references work, and the tables are well formed.
- The word counts, the network risk and the protection against simultaneous guesses hold up.
- The design covers every backend requirement in the project README.
