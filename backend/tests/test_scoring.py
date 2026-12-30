import pytest

from scoring import score_guess

COLORS = {"G": "green", "Y": "yellow", "-": "gray"}


@pytest.mark.parametrize(
    ("answer", "guess", "expected"),
    [
        ("crane", "crane", "GGGGG"),
        ("crane", "slate", "--G-G"),
        ("crane", "eerie", "--Y-G"),  # the last e is green, so the others are gray
        ("speed", "erase", "Y--YY"),  # two e's in both words
        ("apple", "paper", "YYGY-"),  # one p green, the other yellow
        ("crane", "moist", "-----"),
    ],
)
def test_score_guess(answer, guess, expected):
    assert score_guess(guess, answer) == [COLORS[mark] for mark in expected]
