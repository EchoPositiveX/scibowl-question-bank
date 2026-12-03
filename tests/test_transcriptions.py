"""Tests for transcribed text and LaTeX (QB-10)."""

import copy
import json
import textwrap

import pytest

from scibowl_qb import RAW_DIR
from scibowl_qb import transcriptions as tr
from scibowl_qb.convert import to_question
from scibowl_qb.extract import extract_round
from scibowl_qb.validate import validate_question_set

ENTRY = """\
questions:
  - id: ms-set01-m-round03-q07-bonus
    question: {text: "Change the decimal 0.88 to a fraction in lowest terms:", latex: "Change the decimal 0.88 to a fraction in lowest terms:"}
    answer: {text: "22/25", latex: "$\\\\frac{22}{25}$"}
    reviewed: %s
"""


def write(tmp_path, text, name="set01.yaml"):
    folder = tmp_path / "ms"
    folder.mkdir(exist_ok=True)
    (folder / name).write_text(textwrap.dedent(text), encoding="utf-8")
    return tmp_path


_PARSED = {}


def parsed(qid="ms-set01-m-round03-q07-bonus"):
    if not _PARSED:
        _PARSED.update({q["id"]: q for q in (to_question(rq) for rq in extract_round(RAW_DIR / "ms/set01/m_round03.pdf", RAW_DIR))})
    return copy.deepcopy(_PARSED[qid])


def test_repo_transcriptions_load_and_are_well_formed():
    loaded = tr.load()
    assert len([t for t in loaded.values() if t.id.startswith("ms-set01-")]) == 44  # 28 (QB-10) + 16 (QB-36)


def test_unreviewed_transcription_keeps_images(tmp_path):
    status_before = parsed()["quality"]["text_status"]
    q = tr.apply(parsed(), tr.load(write(tmp_path, ENTRY % "false")))
    assert q["question"]["text"] == "Change the decimal 0.88 to a fraction in lowest terms:"
    assert q["answer"]["text"] == "22/25"
    assert q["answer"]["latex"] == "$\\frac{22}{25}$"
    assert q["quality"]["text_status"] == status_before  # images_only whenever the round has images
    assert {"needs_review", "has_math"} <= set(q["quality"]["flags"])


def test_reviewed_transcription_is_verified(tmp_path):
    q = tr.apply(parsed(), tr.load(write(tmp_path, ENTRY % "true")))
    assert q["quality"]["text_status"] == "verified"
    assert "needs_review" not in q["quality"]["flags"]
    assert any("checked against it" in n for n in q["quality"]["notes"])


def with_parser_notes():
    q = parsed()
    q["quality"]["notes"] = ["Corrected: a typo in the PDF",
                             "Printed math missing from the text: question: 3[drawn '']; see the image",
                             "Fraction or root bar in the question; the text may be wrong, see the image",
                             "Could not read the answer's choice letter"]
    return q


def test_reviewed_transcription_drops_notes_about_the_parsed_text(tmp_path):
    # The text these notes describe is replaced, so they would only mislead (code review, 2026-12-03).
    q = tr.apply(with_parser_notes(), tr.load(write(tmp_path, ENTRY % "true")))
    assert q["quality"]["notes"] == ["Corrected: a typo in the PDF",
                                     "Could not read the answer's choice letter",  # no transcribed choices
                                     tr.NOTE_REVIEWED]


def test_reviewed_choices_drop_notes_about_the_parsed_choices(tmp_path):
    entry = (ENTRY % "true").replace("    reviewed:", CHOICES).replace('latex: "$\\\\frac{22}{25}$"}', 'latex: "$\\\\frac{22}{25}$", choice: X}')
    q = tr.apply(with_parser_notes(), tr.load(write(tmp_path, entry)))
    assert q["quality"]["notes"][0] == "Corrected: a typo in the PDF"
    assert not any(n.startswith(tr.PARSED_CHOICE_NOTES + tr.PARSED_TEXT_NOTES) for n in q["quality"]["notes"])


def test_unreviewed_transcription_keeps_parser_notes(tmp_path):
    q = tr.apply(with_parser_notes(), tr.load(write(tmp_path, ENTRY % "false")))
    assert any(n.startswith("Printed math missing") for n in q["quality"]["notes"])


def test_stale_note_prefixes_match_what_the_parser_writes():
    from pathlib import Path
    import scibowl_qb.convert as convert
    source = Path(convert.__file__).read_text(encoding="utf-8")
    for prefix in tr.PARSED_TEXT_NOTES + tr.PARSED_CHOICE_NOTES:
        assert f'"{prefix}' in source or f"f\"{prefix}" in source, prefix


def test_transcribed_question_is_valid(tmp_path):
    q = tr.apply(parsed(), tr.load(write(tmp_path, ENTRY % "true")))
    problems = validate_question_set({"schema_version": 1, "generator": "test", "generated_at": "2026-11-23T00:00:00Z", "questions": [q]})
    assert not [p for p in problems if "image" not in p], problems


def test_other_questions_are_untouched(tmp_path):
    q = parsed("ms-set01-m-round03-q01-tossup")
    before = json.dumps(q, sort_keys=True)
    tr.apply(q, tr.load(write(tmp_path, ENTRY % "false")))
    assert json.dumps(q, sort_keys=True) == before


@pytest.mark.parametrize(
    "text, message",
    [
        ("extra: 1\n", "unknown top-level keys"),
        ("questions:\n  - id: x\n    question: {text: a, latex: a}\n    answer: {text: b, latex: b}\n", "'reviewed'"),
        ("questions:\n  - id: x\n    question: {text: a, latex: '$x'}\n    answer: {text: b, latex: b}\n    reviewed: false\n", "unmatched \\$"),
        ("questions:\n  - id: x\n    question: {text: a}\n    answer: {text: b, latex: b}\n    reviewed: false\n", "'latex'"),
        ("questions:\n  - id: x\n    question: {text: a, latex: a}\n    answer: {text: b, latex: b}\n    choices: {W: {text: a, latex: a}}\n    reviewed: false\n", "W, X, Y and Z"),
    ],
)
def test_bad_files_are_rejected(tmp_path, text, message):
    with pytest.raises(tr.TranscriptionError, match=message):
        tr.load(write(tmp_path, text))


def test_same_question_in_two_files_is_rejected(tmp_path):
    folder = write(tmp_path, ENTRY % "false")
    write(folder, ENTRY % "true", name="again.yaml")
    with pytest.raises(tr.TranscriptionError, match="transcribed in both"):
        tr.load(folder)


CHOICES = "    choices: {W: {text: a, latex: a}, X: {text: b, latex: b}, Y: {text: c, latex: c}, Z: {text: d, latex: d}}\n    reviewed:"


def test_multiple_choice_needs_its_choices(tmp_path):
    entry = (ENTRY % "false").replace("ms-set01-m-round03-q07-bonus", "ms-set01-m-round03-q01-tossup")
    with pytest.raises(tr.TranscriptionError, match="transcribe its choices"):
        tr.apply(parsed("ms-set01-m-round03-q01-tossup"), tr.load(write(tmp_path, entry)))


def test_choices_need_the_answer_letter(tmp_path):
    with pytest.raises(tr.TranscriptionError, match="needs 'choice'"):
        tr.load(write(tmp_path, (ENTRY % "false").replace("    reviewed:", CHOICES)))


def test_choice_letter_needs_choices(tmp_path):
    entry = (ENTRY % "false").replace("    reviewed:", "    reviewed:").replace('latex: "$\\\\frac{22}{25}$"}', 'latex: "$\\\\frac{22}{25}$", choice: X}')
    with pytest.raises(tr.TranscriptionError, match="only for multiple choice"):
        tr.load(write(tmp_path, entry))


def test_choices_restore_multiple_choice(tmp_path):
    # When the parser can't read the choices, the question comes out as short answer.
    entry = (ENTRY % "true").replace("    reviewed:", CHOICES).replace('latex: "$\\\\frac{22}{25}$"}', 'latex: "$\\\\frac{22}{25}$", choice: X}')
    q = tr.apply(parsed(), tr.load(write(tmp_path, entry)))
    assert q["format"] == "multiple_choice"
    assert q["choices"]["X"] == {"text": "b", "latex": "b"}
    assert q["answer"]["choice"] == "X"
    problems = validate_question_set({"schema_version": 1, "generator": "test", "generated_at": "2026-11-23T00:00:00Z", "questions": [q]})
    assert not [p for p in problems if "image" not in p], problems


ACCEPT_ENTRY = """\
questions:
  - id: ms-set01-m-round03-q07-bonus
    question: {text: "q", latex: "q"}
    answer:
      text: "22/25"
      latex: "$\\\\frac{22}{25}$"
      %s
    reviewed: true
"""


def with_printed_accept():
    q = parsed()
    q["answer"]["raw"] = "22/25 (ACCEPT: 0.88)"
    return q


def test_accept_is_transcribed_with_latex(tmp_path):
    entry = ACCEPT_ENTRY % 'accept: [{text: "0.88", latex: "$0.88$"}]'
    q = tr.apply(with_printed_accept(), tr.load(write(tmp_path, entry)))
    assert q["answer"]["accept"] == ["0.88"]
    assert q["answer"]["accept_latex"] == ["$0.88$"]
    problems = validate_question_set({"schema_version": 1, "generator": "test", "generated_at": "2026-11-23T00:00:00Z", "questions": [q]})
    assert not [p for p in problems if "image" not in p], problems


def test_printed_accept_must_be_transcribed(tmp_path):
    with pytest.raises(tr.TranscriptionError, match="has ACCEPT"):
        tr.apply(with_printed_accept(), tr.load(write(tmp_path, ACCEPT_ENTRY % "")))


def test_accept_needs_latex(tmp_path):
    with pytest.raises(tr.TranscriptionError, match="must have text and latex"):
        tr.load(write(tmp_path, ACCEPT_ENTRY % 'accept: ["0.88"]'))


def test_review_page_has_katex_built_in(tmp_path):
    """QB-34: the review page renders math with no web access, so every viewer shows the same thing."""
    import re

    from scibowl_qb import transcription_review

    folder = write(tmp_path, ENTRY % "false")
    data = tmp_path / "questions.json"
    data.write_text(json.dumps({"questions": [{"id": "ms-set01-m-round03-q07-bonus", "images": {}}]}), encoding="utf-8")
    page = transcription_review.render(folder / "ms" / "set01.yaml", data)
    fonts = list((transcription_review.KATEX_DIR / "fonts").glob("*.woff2"))
    assert len(fonts) == 20
    assert page.count("data:font/woff2;base64,") == len(fonts)
    assert "url(fonts/" not in page
    assert not re.search(r'(src|href)="https?:', page)
    assert "katex.renderToString" in page and 'addEventListener("DOMContentLoaded", renderAll)' in page
