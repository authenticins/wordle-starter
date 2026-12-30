# Stage 8: Intermediate Zoom Out Review

**Target:** `docs/designs/backend-design.md`, full file (lines 1-321), at commit e6d4f87
**Reviewer:** `egm-zoom-out`, against the Zoom Out Standard, with the Stage 5 to 7 reports
**Result:** Passes, with document edits suggested. 0 Blockers, 0 Major, 5 new Nits.

The reviewer found the architecture proportionate: one process, two tables, four endpoints and
three small modules. It sees the main risk as applying every earlier suggestion, which would
lengthen the document and add special cases one local player will rarely meet.

## Stage 5 findings, reassessed

| Finding | Position | Comment |
|---|---|---|
| M1, reuse the oldest answer | Agree, lower to Nit | The saving is last-used times, an ordering rule and a changed test. Needs the owner's agreement. |
| N1, derived columns | Agree | Drop `max_guesses`. `word_length` can stay. |
| N2, 122-word list | Agree in part | A linked file would be a third copy. Keep the list until phase 1 is committed, then replace it with the policy and counts. |
| N3, low-level detail | Agree in part | Drop the timings, but keep the scoring steps. |
| N4, frontend decisions | Agree in part | No frontend design exists yet. Shorten to one sentence so the decision is not lost. |
| N5, no plurals | Agree | One clause is enough. |
| N6, decisions recorded twice | Agree | Before dropping 1.10, move the SQLModel choice to 1.8 and the blocked-word policy to 2.2. |

## Stage 6 and 7 suggestions

### Accept, in the simplest form

| Source | Scope | Severity | Simplest acceptable version |
|---|---|---|---|
| Stage 7 #1, unwinnable game | 198 | Nit | No code. "To retire an answer, remove it from `answers.txt` only. It can still be guessed." Removing it from both files during an open game becomes an accepted limit. |
| Stage 7 #2, two error formats | 169-172 | Nit | Add "whose `detail` is a list, not text". No custom error handler. |
| Stage 6 #2, database in git | 289, 300, 321 | Nit | Move the `.gitignore` edit to phase 4. |
| Stage 6 #1, Stage 7 #6, "blocked" and "restored" | 60, 78-81, 187, 198, 216 | Major for a new reader, Nit for architecture | Two sentences in section 1.5, plus the no-plurals clause. |
| Stage 7 #3, "never" contradicted | 39, 61-62 | Nit | Merge the two rows, then add the fallback the owner chooses. |
| Stage 6 #4, Stage 7 #4, unmarked decisions | 8-9 | Nit | "Unmarked items are proposed and are approved with this document." |
| Stage 7 #9, time format | 111, 146 | Nit | "ISO 8601, UTC, ending in `Z`". About one line of code. |
| Stage 7 #11, unknown game ID | 131-136, 163 | Nit | Both endpoints return 404 "Game not found". Treat the ID as plain text. |
| Stage 6 #3, creating a game | 83-88 | Nit | One sentence. "Used" means a game was created with the word. |
| Stage 6 #7, test command | 318 | Nit | Add "with the backend running". |
| Stage 7 #17, #20, #21, wording | 187, 75, 26 | Nit | Replace directly. |

### Decline

| Source | Why |
|---|---|
| Stage 7 #7, two games created at once | Very unlikely with one player, and the result is only a repeated word. |
| Stage 7 #8, reload after a 409 | Frontend guidance. Carry it to that design. |
| Stage 7 #10, enforcing table links | Guards against a case the API cannot produce. |
| Stage 7 #12, size estimate and loading guesses together | Optimization with no measured problem. |
| Stage 7 #14, listing open items | Ask the owner to confirm both, then change their markers. |
| Stage 7 #15, heading levels | Many changed lines with no gain in clarity. |
| Stage 7 #16 and #18, reasons and state terms | Polish. Fix only in lines already being edited. |

### Conflicts to settle before editing

1. **Stage 5 M1 and Stage 7 #3:** one removes the oldest-first rule, the other defines its
   order. The owner decides first.
2. **Stage 5 N3 and Stage 7 #5:** one drops the timings, the other adds to them. Drop them.
3. **Stage 7 #4 and #19, with Stage 5 N6:** marking everything conflicts with fewer tags. One
   default sentence settles it.
4. **Stage 5 N6 and Stage 7 #14:** one removes section 1.10, the other extends it. Remove it.
5. **Stage 5 N4 and Stage 7 #8:** one removes frontend content, the other adds some. Keep it out.
6. **Stage 7 #19 and Stage 6 #3:** if line 125 goes, the new creation sentence should say that
   `games` records used answers.

## New findings

**🔴 Blocker:** None. **🟡 Major:** None.

### 🟢 Nit

- **Z1. One uniqueness rule is redundant** (lines 122-123, 286). Colliding guesses try the same
  `guess_number`, and later repeats are caught by the "Already guessed" check. Keep only
  `game_id` with `guess_number`. Keeping both is harmless.
- **Z2. `guesses.id` has no use** (line 117). Make `game_id` with `guess_number` the primary
  key. Decide before phase 4, because there is no migration tool.
- **Z3. Three rejected alternatives cover one small choice** (lines 181-183). Merge them into
  one row. This also closes Stage 5 N3 on the timings, and Stage 7 #5 and #13.
- **Z4. The oldest-first rule can bring back a retired answer** (lines 256-258, 198). Choosing at
  random from the current list avoids this. If the rule stays, limit it to words still in
  `answers.txt`.
- **Z5. Hand edits to the word files have no stated check** (line 198). Write "edit the files,
  run the tests, restart". Do not add checks at startup.

## Checked, no finding

- Nothing in the repository duplicates the proposed modules.
- The word counts match, and every backend requirement in the project README is covered.

## Reviewer's suggested order

1. Ask the owner about the oldest-first rule, the two Proposed items (lines 63 and 100), and
   what unmarked items mean.
2. Settle the tables (N1, Z1, Z2) before phase 4.
3. Make the accepted edits in one pass. The document should end up shorter than it is now.
