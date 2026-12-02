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


def _base_for(chars: list[dict], i: int) -> dict | None:
    """The nearest larger character on the same printed line, looking left first then right."""
    c = chars[i]
    for step in (-1, 1):
        j = i + step
        while 0 <= j < len(chars) and abs(j - i) <= 6:
            nb = chars[j]
            if abs(nb["x0"] - c["x0"]) > 40:
                break
            if (nb["text"].strip() and nb["size"] >= c["size"] * 1.2
                    and nb["top"] - 6 <= c["top"] <= nb["bottom"] + 2):
                return nb
            j += step
    return None


def find_marks(page_chars: list[dict]) -> list[Mark]:
    """Every mark on one page, in reading order of the characters."""
    chars = [c for c in page_chars if c["text"] and c["text"] != " "]
    marks: list[Mark] = []
    run: list[dict] = []
    run_kind: str | None = None
    run_before = ""

    def flush():
        nonlocal run, run_kind
        if run:
            marks.append(Mark(run_kind, "".join(c["text"] for c in run), run_before,
                              min(c["x0"] for c in run), min(c["top"] for c in run),
                              max(c["x1"] for c in run), max(c["bottom"] for c in run)))
        run, run_kind = [], None

    for i, c in enumerate(chars):
        t = c["text"]
        before = "".join(x["text"] for x in chars[max(0, i - 3):i])
        kind = None
        if t.startswith("(cid:") or "�" in t or (_is_private(t) and not set(t) & _WINGDINGS_ARROWS):
            kind = "symbol"
        elif set(t) & _WINGDINGS_ARROWS and "Wingdings" in c.get("fontname", ""):
            kind = "arrow"
        elif t in _ARROWS:
            kind = "arrow"
        elif t == "√":
            kind = "root"
        elif t.strip():
            base = _base_for(chars, i)
            if base is not None and c["size"] <= base["size"] * 0.85:
                if _center(c) < _center(base) - 1 and t not in _HARMLESS_RAISED:
                    kind = "sup"
                elif _center(c) > _center(base) + 1:
                    kind = "sub"
        if kind in ("sup", "sub"):
            if run and run_kind == kind and abs(run[-1]["top"] - c["top"]) <= 1 and -1 <= c["x0"] - run[-1]["x1"] <= 3:
                run.append(c)
                continue
            flush()
            run, run_kind, run_before = [c], kind, before
            continue
        flush()
        if kind:
            marks.append(Mark(kind, t, before, c["x0"], c["top"], c["x1"], c["bottom"]))
    flush()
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
