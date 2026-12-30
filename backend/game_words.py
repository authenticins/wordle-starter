"""The allowed guesses and possible answers, loaded once when imported."""

import random
from collections.abc import Set
from pathlib import Path

WORDS_DIR = Path(__file__).parent / "words"
WORD_LENGTHS = (5, 6, 7, 8)


def load_words(folder: Path) -> tuple[frozenset[str], dict[int, list[str]]]:
    """Return the allowed guesses, and the answers grouped by length."""
    guesses = frozenset((folder / "guesses.txt").read_text(encoding="utf-8").split())
    answers: dict[int, list[str]] = {length: [] for length in WORD_LENGTHS}
    for word in (folder / "answers.txt").read_text(encoding="utf-8").split():
        answers[len(word)].append(word)
    return guesses, answers


GUESSES, ANSWERS = load_words(WORDS_DIR)


def is_allowed_guess(word: str) -> bool:
    return word in GUESSES


def pick_answer(length: int, used: Set[str]) -> str:
    """Pick a random answer, repeating one only when every answer has been used."""
    answers = ANSWERS[length]
    unused = [word for word in answers if word not in used]
    return random.choice(unused or answers)
