"""Wortkorrekturen und Schnitt der Aufnahme, ohne Modell."""

import numpy as np
import pytest

from wyoming_cohere.engine import CohereEngine, parse_replacements
from wyoming_cohere.vad import FRAME, RATE, Vad


def engine(pieces, texts, replacements=()):
    result = CohereEngine.__new__(CohereEngine)
    result._replacements = parse_replacements(replacements)
    result._vad = type("V", (), {"speech": lambda self, audio: pieces})()
    answers = iter(texts)
    result._recognize = lambda audio, language: next(answers)
    return result


def vad(chances, threshold=0.35):
    result = Vad.__new__(Vad)
    result._threshold = threshold
    result.probabilities = lambda audio: np.array(chances)
    return result


def test_replacements_match_whole_words():
    fix = engine([0], ["Fahr die Rohrläden runter, garagento zu, Garagentor auf."],
                 ["Rohrläden=Rollläden", "Garagento=Garagentor"])
    assert fix.transcribe(b"", "de") == "Fahr die Rollläden runter, Garagentor zu, Garagentor auf."


@pytest.mark.parametrize("pair", ["ohne", "=x", "x="])
def test_bad_replacement(pair):
    with pytest.raises(ValueError):
        parse_replacements([pair])


def test_silence_never_reaches_the_model():
    assert engine([], []).transcribe(bytes(32000), "de") == ""


def test_pieces_are_joined():
    assert engine([0, 1], ["Das Licht", " ist an."]).transcribe(b"", "de") == "Das Licht ist an."


def test_no_speech():
    assert vad([0.1] * 100).speech(np.zeros(100 * FRAME)) == []


def test_edges_are_cropped_but_pauses_kept():
    chances = [0.0] * 50 + [0.9] * 20 + [0.0] * 40 + [0.9] * 20 + [0.0] * 50
    (piece,) = vad(chances).speech(np.zeros(len(chances) * FRAME))
    assert len(piece) == 80 * FRAME + 2 * int(0.3 * RATE)


def test_long_audio_is_split_at_the_pause():
    chances = [0.9] * 700 + [0.0] * 20 + [0.9] * 900
    audio = np.arange(len(chances) * FRAME)
    pieces = vad(chances).speech(audio)
    assert np.array_equal(np.concatenate(pieces), audio)
    assert max(map(len, pieces)) <= 30 * RATE
    assert 700 <= len(pieces[0]) / FRAME <= 720
