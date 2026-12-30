"""Colors for a guess. No database or web code."""

from collections import Counter
from typing import Literal

Color = Literal["green", "yellow", "gray"]


def score_guess(guess: str, answer: str) -> list[Color]:
    """Return one color per letter of the guess.

    Exact matches are claimed first. The answer's remaining letters are then given
    out from left to right, so a repeated letter is never colored more times than
    it appears in the answer.
    """
    colors: list[Color] = ["gray"] * len(guess)
    unmatched: Counter[str] = Counter()

    for i, (guessed, actual) in enumerate(zip(guess, answer, strict=True)):
        if guessed == actual:
            colors[i] = "green"
        else:
            unmatched[actual] += 1

    for i, letter in enumerate(guess):
        if colors[i] != "green" and unmatched[letter] > 0:
            colors[i] = "yellow"
            unmatched[letter] -= 1

    return colors
