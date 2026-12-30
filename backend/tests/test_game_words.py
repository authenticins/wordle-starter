import re

import pytest

import game_words
from game_words import ANSWERS, GUESSES, WORD_LENGTHS, is_allowed_guess, load_words, pick_answer


def test_words_are_lowercase_and_5_to_8_letters():
    all_answers = [word for words in ANSWERS.values() for word in words]
    for word in [*GUESSES, *all_answers]:
        assert re.fullmatch(r"[a-z]{5,8}", word), word


def test_every_answer_is_an_allowed_guess():
    for words in ANSWERS.values():
        assert GUESSES.issuperset(words)


def test_real_words_are_allowed_and_gibberish_is_not():
    assert is_allowed_guess("crane")
    assert not is_allowed_guess("abcde")


@pytest.mark.parametrize("length", WORD_LENGTHS)
def test_picked_answer_has_the_requested_length(length):
    assert len(pick_answer(length, set())) == length


def test_used_answers_are_skipped(monkeypatch):
    monkeypatch.setitem(game_words.ANSWERS, 5, ["crane", "glass", "slate"])
    assert pick_answer(5, {"crane", "slate"}) == "glass"


def test_an_answer_is_returned_when_all_have_been_used(monkeypatch):
    monkeypatch.setitem(game_words.ANSWERS, 5, ["crane", "glass"])
    assert pick_answer(5, {"crane", "glass"}) in {"crane", "glass"}


def test_missing_word_files_raise_an_error(tmp_path):
    with pytest.raises(FileNotFoundError):
        load_words(tmp_path)
