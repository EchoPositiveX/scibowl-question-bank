"""Text and LaTeX transcribed from the question images (QB-10).

Files live in transcriptions/<level>/<set>.yaml. See transcriptions/README.md for the format.
An entry replaces the parsed text of one question. Until a person sets `reviewed: true`,
the question stays `images_only` and flagged `needs_review`, so the website keeps showing
the printed images; after review it becomes `verified` and the website can show the LaTeX.

A multiple choice question whose choices the parser couldn't read comes out as short answer.
Its transcription gives the four choices and `answer.choice`, which makes it multiple choice again.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from pathlib import Path

import yaml

from . import REPO_ROOT

log = logging.getLogger(__name__)

DEFAULT_DIR = REPO_ROOT / "transcriptions"
CHOICE_LETTERS = ("W", "X", "Y", "Z")
# Other answers printed after the main one, e.g. (ACCEPT: ...) and (DO NOT ACCEPT: ...).
# Each is transcribed with text and latex, like the main answer.
ALT_KEYS = ("accept", "do_not_accept")
NOTE_UNREVIEWED = "Text and LaTeX transcribed from the question image (QB-10); not reviewed yet, so the images are still shown"
NOTE_REVIEWED = "Text and LaTeX transcribed from the question image (QB-10) and checked against it"
# Notes convert.to_question writes about the parsed text ("Printed math missing from the text: ...;
# see the image"). A reviewed transcription replaces that text, so they no longer apply.
PARSED_TEXT_NOTES = (
    "Some question text sits in the ANSWER row",
    "Fraction or root bar in the",
    "Raised text with no superscript form",
    "Printed math missing from the text",
    "The ANSWER line has no text",
    "No ANSWER line found",
)
# Notes about the parsed choices, which a reviewed transcription replaces only when it gives them.
PARSED_CHOICE_NOTES = (
    "Choice text missing for",
    "Multiple choice but choices found were",
    "Could not read the answer's choice letter",
)


class TranscriptionError(ValueError):
    """A transcription file is malformed or refers to a question that doesn't exist."""


@dataclass
class Transcription:
    id: str
    question: dict
    answer: dict
    choices: dict | None
    reviewed: bool
    file: Path
    used: int = 0


def _text_field(value, where: str, extra_keys: set[str] = frozenset()) -> dict:
    if not isinstance(value, dict):
        raise TranscriptionError(f"{where}: must have text and latex")
    unknown = set(value) - {"text", "latex"} - extra_keys
    if unknown:
        raise TranscriptionError(f"{where}: unknown keys {sorted(unknown)}")
    for key in ("text", "latex"):
        if not isinstance(value.get(key), str) or not value[key].strip():
            raise TranscriptionError(f"{where}: '{key}' must be a non-empty string")
    if value["latex"].replace("\\$", "").count("$") % 2:
        raise TranscriptionError(f"{where}: latex has an unmatched $")
    return value


def load_file(path: Path) -> list[Transcription]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    unknown = set(data) - {"source", "questions"}
    if unknown:
        raise TranscriptionError(f"{path}: unknown top-level keys {sorted(unknown)}")
    result = []
    for i, entry in enumerate(data.get("questions") or []):
        where = f"{path} questions[{i}]"
        extra = set(entry) - {"id", "question", "answer", "choices", "reviewed"}
        if extra:
            raise TranscriptionError(f"{where}: unknown keys {sorted(extra)}")
        if not isinstance(entry.get("id"), str):
            raise TranscriptionError(f"{where}: missing 'id'")
        where = f"{path} {entry['id']}"
        question = _text_field(entry.get("question"), f"{where} question")
        answer = _text_field(entry.get("answer"), f"{where} answer", {*ALT_KEYS, "choice"})
        for key in ALT_KEYS:
            if key in answer:
                if not isinstance(answer[key], list) or not answer[key]:
                    raise TranscriptionError(f"{where} answer: '{key}' must be a list of answers, each with text and latex")
                answer[key] = [_text_field(a, f"{where} answer.{key}[{j}]") for j, a in enumerate(answer[key])]
        choices = entry.get("choices")
        if choices is not None:
            if not isinstance(choices, dict) or set(choices) != set(CHOICE_LETTERS):
                raise TranscriptionError(f"{where}: choices must have exactly W, X, Y and Z")
            choices = {k: _text_field(v, f"{where} choices.{k}") for k, v in choices.items()}
        if choices is not None and answer.get("choice") not in CHOICE_LETTERS:
            raise TranscriptionError(f"{where} answer: multiple choice needs 'choice', the letter of the right answer (W, X, Y or Z)")
        if choices is None and "choice" in answer:
            raise TranscriptionError(f"{where} answer: 'choice' is only for multiple choice; add the four choices too")
        if not isinstance(entry.get("reviewed"), bool):
            raise TranscriptionError(f"{where}: 'reviewed' must be true or false")
        result.append(Transcription(entry["id"], question, answer, choices, entry["reviewed"], Path(path)))
    return result


def load(directory: Path = DEFAULT_DIR) -> dict[str, Transcription]:
    """All transcriptions under directory, by question ID."""
    by_id: dict[str, Transcription] = {}
    for path in sorted(Path(directory).glob("*/*.yaml")):
        for t in load_file(path):
            if t.id in by_id:
                raise TranscriptionError(f"{t.id} is transcribed in both {by_id[t.id].file} and {path}")
            by_id[t.id] = t
    return by_id


def apply(question: dict, transcriptions: dict[str, Transcription]) -> dict:
    """Replace this question's text with its transcription, if there is one. Returns the question."""
    t = transcriptions.get(question["id"])
    if t is None:
        return question
    if t.choices is None and question["choices"] is not None:
        raise TranscriptionError(f"{t.id}: the question is multiple choice; transcribe its choices W, X, Y and Z and answer.choice")
    question["question"]["text"] = t.question["text"]
    question["question"]["latex"] = t.question["latex"]
    if t.choices:
        if question["choices"] is None:
            # The parser couldn't read the choices and fell back to short answer.
            question["format"] = "multiple_choice"
            question["quality"]["notes"].append("Multiple choice: the choices and answer letter come from the transcription (QB-10)")
        question["choices"] = {k: {"text": t.choices[k]["text"], "latex": t.choices[k]["latex"]} for k in CHOICE_LETTERS}
    # Every ACCEPT or DO NOT ACCEPT printed in the answer must be transcribed too, so the typeset
    # answer never leaves out what the moderator should accept.
    raw = question["answer"].get("raw", "").upper()
    missing = [k for k, word in (("accept", "ACCEPT"), ("do_not_accept", "DO NOT ACCEPT"))
               if k not in t.answer and (word in raw.replace("DO NOT ACCEPT", "") if k == "accept" else word in raw)]
    if missing:
        raise TranscriptionError(f"{t.id}: the printed answer has {', '.join(m.upper().replace('_', ' ') for m in missing)}; "
                                 f"add it under answer.{missing[0]} with text and latex")
    answer = question["answer"]
    answer["text"] = t.answer["text"]
    answer["latex"] = t.answer["latex"]
    if t.choices:
        answer["choice"] = t.answer["choice"]
    for key in ALT_KEYS:
        answer.pop(key, None)
        answer.pop(f"{key}_latex", None)
        if key in t.answer:
            answer[key] = [a["text"] for a in t.answer[key]]
            answer[f"{key}_latex"] = [a["latex"] for a in t.answer[key]]
    t.used += 1

    quality = question["quality"]
    flags = set(quality["flags"])
    fields = [t.question, t.answer, *(t.choices or {}).values(), *(a for k in ALT_KEYS for a in t.answer.get(k, []))]
    if any("$" in f["latex"] for f in fields):
        flags.add("has_math")
    if t.reviewed:
        quality["text_status"] = "verified"
        flags.discard("needs_review")
        stale = PARSED_TEXT_NOTES + (PARSED_CHOICE_NOTES if t.choices else ())
        quality["notes"] = [n for n in quality["notes"] if not n.startswith(stale)]
        quality["notes"].append(NOTE_REVIEWED)
    else:
        # text_status stays as the parser set it: images_only whenever there are images.
        flags.add("needs_review")
        quality["notes"].append(NOTE_UNREVIEWED)
    quality["flags"] = sorted(flags)
    return question
