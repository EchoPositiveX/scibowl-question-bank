"""Printed math that flat text used to lose (QB-45 to QB-51).

Each batch of the fix adds the questions John reviewed against their PDF images to
EXPECTED, so the text stays exactly as printed.
"""

from functools import lru_cache

import pytest

from scibowl_qb import RAW_DIR
from scibowl_qb.convert import to_question
from scibowl_qb.extract import extract_round
from scibowl_qb.marks import is_plain_raised, script_runs, to_superscript


@lru_cache(maxsize=None)
def _round(pdf_rel: str) -> dict:
    return {q["id"]: q for q in (to_question(rq) for rq in extract_round(RAW_DIR / pdf_rel, RAW_DIR))}


def _char(text, x0, top, size=12.0):
    return {"text": text, "x0": x0, "x1": x0 + size * 0.5, "top": top, "bottom": top + size, "size": size}


def test_to_superscript():
    assert to_superscript("3") == "³"
    assert to_superscript("–10") == "⁻¹⁰"
    assert to_superscript("x+1") == "ˣ⁺¹"
    assert to_superscript("n/k") is None  # no superscript slash: the question is flagged instead
    assert to_superscript("q") is None


def test_ordinals_and_degrees_stay_plain():
    assert is_plain_raised("th", "5")
    assert is_plain_raised("o", "100")
    assert not is_plain_raised("2", "x")


def test_raised_digit_after_its_base_is_a_superscript():
    chars = [_char("2", 100, 100), _char("3", 106, 97, 8)]
    runs = list(script_runs(chars))
    assert [(k, "".join(c["text"] for c in r)) for k, r, _b, _ in runs] == [("sup", "3")]


def test_stacked_fraction_under_a_choice_letter_is_not_a_superscript():
    # Set 7 Round 14 toss-up 15 prints 3 over 4 below "X)", just above "Y)": the 4 sits near the
    # top of the Y but isn't beside it, so it must not become "Y)⁴".
    chars = [_char("X", 72, 169), _char(")", 79, 169), _char("3", 86, 182, 8.5), _char("4", 86, 195, 8.5),
             _char("Y", 72, 196.4), _char(")", 79, 196.4)]
    assert not [k for k, *_ in script_runs(chars) if k == "sup"]


# (pdf, question id, {field: expected text}) for questions checked against the PDF.
EXPECTED = [
    ("ms/set01/m_round09.pdf", "ms-set01-m-round09-q01-tossup", {"question": "Find the product of 2³ × 3²:"}),
    ("ms/set01/m_round09.pdf", "ms-set01-m-round09-q19-tossup", {"answer": "6.02 × 10²⁴"}),
    ("ms/set02/sample_questions_r1.pdf", "ms-set02-sample-questions-r1-q04-bonus",
     {"question": "What is the integer value of 10⁵ divided by 10³?"}),
    ("ms/set03/Round-3C-MS.pdf", "ms-set03-round-3c-ms-q17-bonus",
     {"question": "Which of the following is the product of 3.14 and 9³:"}),
]


@pytest.mark.parametrize("pdf, question_id, expected", EXPECTED, ids=[e[1] for e in EXPECTED])
def test_math_text_matches_pdf(pdf, question_id, expected):
    q = _round(pdf)[question_id]
    for field, text in expected.items():
        actual = q["question"]["text"] if field == "question" else (
            q["answer"]["text"] if field == "answer" else q["choices"][field]["text"])
        assert actual == text
