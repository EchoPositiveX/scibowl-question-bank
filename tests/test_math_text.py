"""Printed math that flat text used to lose (QB-45 to QB-51).

`golden/math_text.yaml` holds every question whose text a batch of this fix changed and John
checked against its PDF image, with the text as approved. Each case parses only its own round,
so `pytest tests/test_math_text.py -k set03` runs one set.
"""

from functools import cache
from pathlib import Path

import pytest
import yaml

from scibowl_qb import RAW_DIR
from scibowl_qb import corrections as corr
from scibowl_qb import transcriptions as tr
from scibowl_qb.convert import to_question
from scibowl_qb.extract import extract_round
from scibowl_qb.marks import is_plain_raised, script_runs, to_superscript

APPROVED = yaml.safe_load((Path(__file__).parent / "golden" / "math_text.yaml").read_text(encoding="utf-8"))["questions"]


@cache
def _round(pdf: str) -> dict:
    corrections = corr.load()
    transcriptions = tr.load()
    raw = extract_round(RAW_DIR / pdf, RAW_DIR, corrections=corrections)
    questions = (tr.apply(corr.apply_question_corrections(to_question(rq), corrections), transcriptions) for rq in raw)
    return {q["id"]: q for q in questions}


def _char(text, x0, top, size=12.0):
    return {"text": text, "x0": x0, "x1": x0 + size * 0.5, "top": top, "bottom": top + size, "size": size}


def test_to_superscript():
    assert to_superscript("3") == "³"
    assert to_superscript("–10") == "⁻¹⁰"
    assert to_superscript("x+1") == "ˣ⁺¹"
    assert to_superscript("n/k") is None  # no superscript slash: the question is flagged instead
    assert to_superscript("q") is None


def test_ordinals_after_numbers_and_degrees_stay_plain():
    assert is_plain_raised("th", "5")
    assert is_plain_raised("o", "100")
    assert not is_plain_raised("th", "e n")  # "the nᵗʰ term" (Set 14 Round 2 bonus 23)
    assert not is_plain_raised("2", "x")


def test_raised_digit_after_its_base_is_a_superscript():
    chars = [_char("2", 100, 100), _char("3", 106, 97, 8)]
    runs = list(script_runs(chars))
    assert [(k, "".join(c["text"] for c in r)) for k, r, _b, _ in runs] == [("sup", "3")]


def test_charge_sign_in_a_smaller_font_stays_in_the_superscript():
    # Set 5 Round 15 bonus 9 prints PO₄³⁻ with the minus in a 3.4 pt symbol font.
    chars = [dict(_char(")", 199.1, 304.7, 10.8), x1=202.7), dict(_char("3", 202.8, 302.7, 7.0), x1=206.6),
             {"text": "−", "x0": 206.7, "x1": 208.5, "top": 308.4, "bottom": 311.8, "size": 3.4}]
    runs = list(script_runs(chars))
    assert [(k, "".join(c["text"] for c in r)) for k, r, _b, _ in runs] == [("sup", "3−")]


def test_stacked_fraction_under_a_choice_letter_is_not_a_superscript():
    # Set 7 Round 14 toss-up 15 prints 3 over 4 below "X)", just above "Y)": the 4 sits near the
    # top of the Y but isn't beside it, so it must not become "Y)⁴".
    chars = [_char("X", 72, 169), _char(")", 79, 169), _char("3", 86, 182, 8.5), _char("4", 86, 195, 8.5),
             _char("Y", 72, 196.4), _char(")", 79, 196.4)]
    assert not [k for k, *_ in script_runs(chars) if k == "sup"]


@pytest.mark.parametrize("case", APPROVED, ids=[c["id"] for c in APPROVED])
def test_math_text_matches_approved(case):
    q = _round(case["pdf"])[case["id"]]
    assert q["question"]["text"] == case["question"]
    assert q["answer"]["raw"] == case["answer"]
    for letter, text in (case.get("choices") or {}).items():
        assert q["choices"][letter]["text"] == text
    assert ("needs_review" in q["quality"]["flags"]) == case.get("flagged", False)
