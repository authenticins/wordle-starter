# Stage 5: Initial Zoom Out Review

**Target:** `docs/designs/backend-design.md`, full file (lines 1-321), at commit e6d4f87
**Reviewer:** `egm-zoom-out`, against the Zoom Out Standard
**Result:** Passes with changes suggested. 0 Blockers, 1 Major, 6 Nits.

## 🔴 Blocker

None. The reviewer found the objective and motivation clear, and found that the design
addresses the README's backend requirements.

## 🟡 Major

### M1. Reusing the oldest answer is speculative

- **Scope:** line 62 (rule), lines 256-258 (selection), lines 261-262 (test)
- **Rationale:** One player must create at least 2,002 games of one length before this runs.
  Supporting it means the answer picker needs last-used times, an ordering rule and a test.
- **Suggestion:** Keep "never repeat while unused answers remain". Once a length runs out,
  choose at random from all its answers.
- **Note:** Line 62 is Approved, so this needs the owner's agreement. The reviewer says the
  cost is modest and that keeping it is not a design failure.

## 🟢 Nit

### N1. `games` stores values that can be derived

- **Scope:** lines 108-109
- **Rationale:** `word_length` is the length of the answer, and `max_guesses` is that plus one.
  The document rejects storing colors for the same reason. Stored copies can disagree.
- **Suggestion:** Drop `max_guesses` and calculate it. `word_length` could go too, though
  keeping it for filtering is defensible. Storing `status` is reasonable. The API is unchanged.

### N2. The 122-word list is inside the design

- **Scope:** lines 240-249, line 216
- **Rationale:** It is data, not architecture, and duplicates `guesses.txt` after phase 1.
- **Suggestion:** Keep the policy and the counts. Move the words to a linked file or the commit.
- **Not checked by the reviewer:** whether any of the 122 words are already in `guesses.txt`.

### N3. Implementation-level detail

- **Scope:** lines 268-271, line 181, lines 237-238
- **Rationale:** The scoring steps are close to pseudocode, and the timings are more precise
  than the choice of a set needs.
- **Suggestion:** Reduce scoring to one sentence plus the example table, and drop the timings.
  The reviewer calls this mild, because Part 2 is an implementation plan.

### N4. Frontend decisions in the API section

- **Scope:** lines 151-152 ("Show more"), lines 154-156 ("Completed" label)
- **Rationale:** The frontend is out of scope, and these do not change the API.
- **Suggestion:** Move them to the later frontend design.

### N5. The "answers are never plural" rule is missing

- **Scope:** section 1.4, line 80
- **Rationale:** The project README requires it, but this document never says it is handled.
- **Suggestion:** State that `answers.txt` already excludes plurals.

### N6. Decisions are recorded twice

- **Scope:** section 1.10, against lines 129, 151 and 197 and section 1.8
- **Rationale:** A change needs two edits.
- **Suggestion:** Keep the inline markers, move the SQLModel choice to section 1.8, drop 1.10.

## Checked and not flagged

- No existing code in the repository duplicates the proposed modules.
- SQLite with SQLModel, `GET /games`, the uniqueness rules, and the lack of pagination,
  migrations, caching and accounts.

## Reviewer's suggested order

Decide M1 first, then N1 before the tables are created, because there is no migration tool.
The rest are document edits.
