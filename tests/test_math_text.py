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


def test_stacked_fraction_after_a_label_is_not_a_subscript():
    # Set 6 Round 2 bonus 4 prints ANSWER: then 1 over 4 in a smaller font: not "₁ 4".
    chars = [_char(":", 120, 488, 11), _char("1", 126.4, 500.7, 8.5), _char("4", 126.4, 513.8, 8.5)]
    assert not list(script_runs(chars))


def test_subscripts_on_consecutive_choice_lines_stay_subscripts():
    # Set 7 Round 7 toss-up 18 lists X) H₂O above Y) C₆H₁₂O₆, the two lowered digits one above the other.
    chars = [_char("H", 86, 507.3, 11), _char("2", 94.6, 511.5, 7), _char("C", 86, 520, 11), _char("6", 94.6, 524.2, 7)]
    assert [k for k, *_ in script_runs(chars)] == ["sub", "sub"]


def test_state_symbol_split_from_its_closing_parenthesis_stays_plain():
    from scibowl_qb.marks import subscript_form
    assert subscript_form("2(l") == "₂(l"
    assert subscript_form("4(aq)") == "₄(aq)"


def test_marks_from_the_previous_answer_are_not_counted():
    from scibowl_qb.marks import Mark, marks_in
    sub = Mark("sub", "2", "12O", 179.3, 562.1, 183.2, 569.2)  # in toss-up 18's answer line
    assert not marks_in([sub], 72, 571.2, 540, 700)  # the bonus starts on the next line


def test_exponents_on_consecutive_choice_lines_stay_superscripts():
    # Set 13 Round 9A toss-up 11 lists W) 10⁻¹⁶ above X) 10⁻¹³: each exponent has its own base.
    chars = [_char("1", 86, 100, 11), _char("0", 92, 100, 11), _char("–", 98.5, 97, 7), _char("1", 102.5, 97, 7),
             _char("1", 86, 112.6, 11), _char("0", 92, 112.6, 11), _char("–", 98.5, 109.6, 7), _char("1", 102.5, 109.6, 7)]
    assert [k for k, *_ in script_runs(chars)] == ["sup", "sup"]


def test_state_symbol_in_a_smaller_letter_stays_together():
    # Set 5 Round 3 bonus 13 prints H₂O(l) with the l in a 4.8 pt font.
    chars = [_char("O", 181.6, 301.6, 10.8), dict(_char("(", 190.1, 306, 7), x1=192.4),
             dict(_char("l", 192.4, 306.5, 4.8), x1=193.8), dict(_char(")", 193.8, 306, 7), x1=196.1)]
    runs = list(script_runs(chars))
    assert [(k, "".join(c["text"] for c in r)) for k, r, _b, _ in runs] == [("sub", "(l)")]
