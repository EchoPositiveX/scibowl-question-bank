"""Find printed math that plain text extraction can lose (QB-45 to QB-51).

A "mark" is something on the page that a flat line of text can't show by itself:

- ``sup``: a run of small characters printed above the line (2³, 10⁻⁵, 2^(x+1))
- ``sub``: a run of small characters printed below the line (log₃, H₂O)
- ``root``: a √ sign
- ``arrow``: an arrow, including Wingdings arrows that extract as "à"
- ``symbol``: a symbol-font character with no real Unicode meaning (private use area),
  a "(cid:NNNN)" code, or the replacement character

Marks come from the PDF, not from the parsed text, so a scan of every page lists every
place the text could be wrong, whether or not anyone has reported it.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

# Small raised characters that are already right as plain text (registered sign, degree signs).
_HARMLESS_RAISED = set("®™°º˚*")
_ARROWS = set("→←↔⇌⇒⇄⟶")
_WINGDINGS_ARROWS = {"", "à"}  # Wingdings right arrow, as code point and as Latin-1


@dataclass
class Mark:
    kind: str  # sup, sub, root, arrow, symbol
    text: str  # the characters involved, e.g. "3" for 2³ or "(cid:3437)"
    before: str  # up to a few printed characters just before, for context
    x0: float
    top: float
    x1: float
    bottom: float

    def describe(self) -> str:
        if self.kind == "sup":
            return f"{self.before}^{self.text}"
        if self.kind == "sub":
            return f"{self.before}_{self.text}"
        return f"{self.before}[{self.kind} {self.text!r}]"


def _is_private(ch: str) -> bool:
    return any(0xE000 <= ord(c) <= 0xF8FF for c in ch)


def _center(c: dict) -> float:
    return (c["top"] + c["bottom"]) / 2


def _bigger_beside(c: dict, nb: dict) -> bool:
    return (bool(nb["text"].strip()) and nb["size"] >= c["size"] * 1.2
            and nb["top"] - 6 <= c["top"] <= nb["bottom"] + 2)


def _chain_end(chars: list[dict], i: int) -> int:
    """Index after the run of same-size, same-height characters printed side by side from chars[i]."""
    j = i + 1
    while (j < len(chars) and abs(chars[j]["size"] - chars[i]["size"]) <= 0.1
           and abs(chars[j]["top"] - chars[j - 1]["top"]) <= 1 and -1 <= chars[j]["x0"] - chars[j - 1]["x1"] <= 3):
        j += 1
    return j


def script_runs(page_chars: list[dict]):
    """Yield (kind, chars, base, before) for each run of small characters printed above ("sup")
    or below ("sub") a larger character right beside them: after it (2³, H₂O) or before it (¹⁴C).
    Characters merely near a larger one, like a stacked fraction under a choice letter, don't count.
    The chars are the same dicts as in page_chars, so callers can change them."""
    chars = [c for c in page_chars if c["text"] and c["text"] != " "]
    i = 0
    while i < len(chars):
        j = _chain_end(chars, i)
        run = chars[i:j]
        first, last = run[0], run[-1]
        base = None
        if i > 0 and _bigger_beside(first, chars[i - 1]) and -1 <= first["x0"] - chars[i - 1]["x1"] <= 4:
            base = chars[i - 1]
        elif j < len(chars) and _bigger_beside(last, chars[j]) and -1 <= chars[j]["x0"] - last["x1"] <= 2:
            base = chars[j]
        if base is not None and first["size"] <= base["size"] * 0.85:
            kind = None
            if _center(first) < _center(base) - 1 and not set("".join(c["text"] for c in run)) <= _HARMLESS_RAISED:
                kind = "sup"
            elif _center(first) > _center(base) + 1:
                kind = "sub"
            if kind == "sup":
                # A charge sign set in a smaller symbol font right after the raised digits belongs to
                # them, as in PO₄³⁻ (Set 5): its tiny glyph box says nothing about its height.
                while (j < len(chars) and chars[j]["text"] in "−-–+" and chars[j]["size"] < first["size"]
                       and -1 <= chars[j]["x0"] - chars[j - 1]["x1"] <= 3):
                    run.append(chars[j])
                    j += 1
            if kind:
                yield kind, run, base, "".join(x["text"] for x in chars[max(0, i - 3):i])
        i = j


# Superscript letters ordinals use ("5th", "1st"), and a raised "o" after a digit (a degree sign,
# handled in extract.normalize_chars): plain text already reads right without them raised.
ORDINALS = {"th", "st", "nd", "rd"}

_SUP = dict(zip("0123456789+-−–=()nixyabcdefghjklmoprstuvwz",
                "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁻⁻⁼⁽⁾ⁿⁱˣʸᵃᵇᶜᵈᵉᶠᵍʰʲᵏˡᵐᵒᵖʳˢᵗᵘᵛʷᶻ"))
SUPERSCRIPTS = set(_SUP.values())


_SUB = dict(zip("0123456789+-−–=()aehijklmnoprstuvx",
                "₀₁₂₃₄₅₆₇₈₉₊₋₋₋₌₍₎ₐₑₕᵢⱼₖₗₘₙₒₚᵣₛₜᵤᵥₓ"))
SUBSCRIPTS = set(_SUB.values())


def to_subscript(text: str) -> str | None:
    """Text in Unicode subscript characters, or None if any character has none (q, A, ...)."""
    text = text.replace(" ", "")
    if not text or any(ch not in _SUB for ch in text):
        return None
    return "".join(_SUB[ch] for ch in text)


_STATE = re.compile(r"\((aq|g|s|l)\)$", re.IGNORECASE)


def subscript_form(text: str) -> str | None:
    """How a lowered run reads as text: Unicode subscripts (H₂O, log₃, x₁), with a state symbol
    left as plain text after them, as chemistry writes it (SO₄(aq)). None if any other character
    has no subscript form (a lowered T or A), so the question is flagged instead."""
    text = text.replace(" ", "")
    state = _STATE.search(text)
    head, tail = (text[:state.start()], state.group(0)) if state else (text, "")
    if not head:
        return tail or None
    sub = to_subscript(head)
    return None if sub is None else sub + tail


def is_plain_raised(text: str, before: str) -> bool:
    """A raised run that needs no superscript: an ordinal suffix after a number ("5th") or a degree
    "o". After a letter, "th" is a superscript like any other ("the nᵗʰ term")."""
    return before[-1:].isdigit() and (text.lower() in ORDINALS or text in ("o", "O"))


def to_superscript(text: str) -> str | None:
    """Text in Unicode superscript characters, or None if any character has none (q, A, ...)."""
    text = text.replace(" ", "")
    if not text or any(ch not in _SUP for ch in text):
        return None
    return "".join(_SUP[ch] for ch in text)


def find_marks(page_chars: list[dict]) -> list[Mark]:
    """Every mark on one page."""
    chars = [c for c in page_chars if c["text"] and c["text"] != " "]
    marks: list[Mark] = []
    for i, c in enumerate(chars):
        t = c["text"]
        kind = None
        font = c.get("fontname", "")
        if t.startswith("(cid:") or "\ufffd" in t or (_is_private(t) and not set(t) & _WINGDINGS_ARROWS):
            kind = "symbol"
        elif t == "!" and ("Symbol" in font or "CambriaMath" in font):
            kind = "symbol"  # a math sign (minus, root) that extracts as "!" (Sets 3 and 4)
        elif set(t) & _WINGDINGS_ARROWS and "Wingdings" in c.get("fontname", ""):
            kind = "arrow"
        elif t in _ARROWS:
            kind = "arrow"
        elif t == "√":
            kind = "root"
        if kind:
            before = "".join(x["text"] for x in chars[max(0, i - 3):i])
            marks.append(Mark(kind, t, before, c["x0"], c["top"], c["x1"], c["bottom"]))
    for kind, run, _base, before in script_runs(chars):
        marks.append(Mark(kind, "".join(c["text"] for c in run), before,
                          min(c["x0"] for c in run), min(c["top"] for c in run),
                          max(c["x1"] for c in run), max(c["bottom"] for c in run)))
    return marks


def marks_in(marks: list[Mark], x0: float, top: float, x1: float, bottom: float, slack: float = 4) -> list[Mark]:
    return [m for m in marks if m.x1 >= x0 - slack and m.x0 <= x1 + slack
            and m.bottom >= top - slack and m.top <= bottom + slack]


_SPACES = re.compile(r"\s+")


def squash(text: str) -> str:
    return _SPACES.sub("", text)


def find_drawn(page) -> list[Mark]:
    """Math drawn as vector graphics instead of text: a cluster of slanted lines or curves,
    such as a square root sign drawn as a tick and a bar. Straight horizontal or vertical
    rules (underlines, fraction bars, table borders) are left out."""
    objs = []
    for o in list(page.lines) + list(page.curves):
        w, h = o["x1"] - o["x0"], o["bottom"] - o["top"]
        slanted = o["object_type"] == "curve" or (w > 0.5 and h > 0.5)
        if slanted and w < 200 and h < 60:
            objs.append([o["x0"], o["top"], o["x1"], o["bottom"]])
    clusters: list[list[float]] = []
    for b in sorted(objs):
        for c in clusters:
            if b[0] <= c[2] + 3 and b[2] >= c[0] - 3 and b[1] <= c[3] + 3 and b[3] >= c[1] - 3:
                c[0], c[1], c[2], c[3] = min(c[0], b[0]), min(c[1], b[1]), max(c[2], b[2]), max(c[3], b[3])
                break
        else:
            clusters.append(list(b))
    chars = [c for c in page.chars if c["text"].strip()]
    marks = []
    for x0, top, x1, bottom in clusters:
        under = "".join(c["text"] for c in chars if c["x0"] >= x0 - 1 and c["x1"] <= x1 + 2
                        and c["top"] >= top - 3 and c["bottom"] <= bottom + 3)
        before = "".join(c["text"] for c in chars if x0 - 20 <= c["x1"] <= x0 + 1
                         and abs(c["top"] - top) < 12)[-3:]
        marks.append(Mark("drawn", under, before, x0, top, x1, bottom))
    return marks


def find_images(page) -> list[Mark]:
    """Pictures placed in the text, such as an equation pasted as an image (π, √150, 10⁷ in Set 4).
    Text extraction can't see them at all, so the text just skips them."""
    chars = [c for c in page.chars if c["text"].strip()]
    marks = []
    for im in page.images:
        x0, top, x1, bottom = im["x0"], im["top"], im["x1"], im["bottom"]
        if x1 - x0 > 400 or bottom - top > 200:
            continue  # a full-width picture or diagram is not inline math
        before = "".join(c["text"] for c in chars if x0 - 20 <= c["x1"] <= x0 + 1
                         and abs(c["top"] - top) < 12)[-3:]
        marks.append(Mark("image", "", before, x0, top, x1, bottom))
    return marks
