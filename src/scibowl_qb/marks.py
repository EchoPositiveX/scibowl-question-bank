"""Find printed math that plain text extraction can lose (QB-45 to QB-51).

A "mark" is something on the page that a flat line of text can't show by itself:

- ``sup``: a run of small characters printed above the line (2³, 10⁻⁵, 2^(x+1))
- ``sub``: a run of small characters printed below the line (log₃, H₂O)
- ``root``: a √ sign
- ``arrow``: an arrow, including Wingdings arrows that extract as "à"
- ``symbol``: a symbol-font character with no real Unicode meaning (private use area),
  a "(cid:NNNN)" code, or the replacement character
- ``mapped``: a symbol-font code that ``map_symbols`` turned into the character the PDF
  shows (a Wingdings arrow, a Symbol-font minus, a Cambria Math glyph code)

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


# Adobe Symbol font codes, which some PDFs extract as private-use characters U+F0xx.
_SYMBOL_GREEK = dict(zip("abgdezhqiklmnxprstufcywABGDEZHQIKLMNXPRSTUFCYW",
                         "αβγδεζηθικλμνξπρστυφχψωΑΒΓΔΕΖΗΘΙΚΛΜΝΞΠΡΣΤΥΦΧΨΩ"))
_SYMBOL_SIGNS = {0x2D: "−", 0xA3: "≤", 0xAE: "→", 0xB0: "°", 0xB1: "±", 0xB3: "≥", 0xB4: "×",
                 0xB8: "÷", 0xB9: "≠", 0xD6: "√"}
# Cambria Math glyph codes that Set 8's equations extract as "(cid:N)": italic letters at two
# sizes, digits, signs, root signs of three sizes and tall parentheses.
_CAMBRIA_CIDS = {**{1853 + k: chr(ord("a") + k) for k in range(26)},
                 **{3028 + k: chr(ord("a") + k) for k in range(26)},
                 **{2868 + k: str(k) for k in range(10)},
                 2879: "−", 3397: "+", 3398: "−", 3404: "=", 3493: "√", 3495: "√", 3496: "√",
                 4666: "(", 4667: ")"}
_CID = re.compile(r"\(cid:(\d+)\)$")


def symbol_text(c: dict) -> str | None:
    """The character the PDF shows for a symbol-font code, or None if it isn't one we know.

    - Wingdings right arrows (Sets 1 and 3), which extract as U+F0E0 or "à".
    - Set 3's Symbol font, which numbers its glyphs from "!": "!" is a minus sign, '"' a
      times sign, and "⏐" plus a private-use piece an absolute-value bar.
    - Set 4's Cambria Math "!", a root sign.
    - Adobe Symbol codes as U+F0xx (Set 8's θ, °, √ and minus).
    - Set 8's Cambria Math glyph codes, "(cid:N)".
    """
    t, font = c["text"], c.get("fontname", "")
    if "Wingdings" in font and t and set(t) <= _WINGDINGS_ARROWS:
        return "→"
    if font.endswith("+Symbol"):
        if t == "!":
            return "−"
        if t == '"':
            return "×"
        if t.startswith("⏐"):
            return "|"
    if "CambriaMath" in font and t == "!":
        return "√"
    if len(t) == 1 and 0xF020 <= ord(t) <= 0xF0FF and "Symbol" in font:
        code = ord(t) - 0xF000
        return _SYMBOL_SIGNS.get(code) or _SYMBOL_GREEK.get(chr(code))
    if "Cambria" in font and (m := _CID.match(t)):
        return _CAMBRIA_CIDS.get(int(m.group(1)))
    return None


def map_symbols(chars: list[dict]) -> None:
    """Replace known symbol-font codes with the characters the PDF shows, in place, keeping
    the code under "mapped_from" so the mark scan can check the text shows it."""
    for c in chars:
        if "mapped_from" not in c and (real := symbol_text(c)) is not None:
            c["mapped_from"] = c["text"]
            c["text"] = real


def underlined_signs(page) -> None:
    """Read "<" or ">" with a short rule drawn under it as "≤" or "≥", in place (Set 2 prints
    "numbers ≤ 10" as an underlined "<")."""
    rules = [o for o in page.rects + page.lines if o["bottom"] - o["top"] < 1.5 and o["x1"] - o["x0"] < 15]
    for c in page.chars:
        if c["text"] not in "<>" or not c["text"] or "mapped_from" in c:
            continue
        width = c["x1"] - c["x0"]
        for o in rules:
            overlap = min(o["x1"], c["x1"]) - max(o["x0"], c["x0"])
            if overlap >= 0.7 * width and c["bottom"] - 3 <= o["top"] <= c["bottom"] + 4:
                c["mapped_from"] = c["text"] + "_"
                c["text"] = "≤" if c["text"] == "<" else "≥"
                break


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


def _has_own_base(o: dict, chars: list[dict]) -> bool:
    """True if o is part of a raised or lowered run that has a larger character beside it."""
    line = [c for c in chars if abs(c["size"] - o["size"]) <= 0.1 and abs(c["top"] - o["top"]) <= 1]
    line.sort(key=lambda c: c["x0"])
    k = next(i for i, c in enumerate(line) if c is o)
    a = b = k
    while a > 0 and -1 <= line[a]["x0"] - line[a - 1]["x1"] <= 3:
        a -= 1
    while b + 1 < len(line) and -1 <= line[b + 1]["x0"] - line[b]["x1"] <= 3:
        b += 1
    first, last = line[a], line[b]
    big = [n for n in chars if n["size"] >= o["size"] * 1.2 and n["text"].strip()]
    if any(n["x0"] < o["x1"] - 1 and n["x1"] > o["x0"] + 1 and n["top"] < o["bottom"] - 1 and n["bottom"] > o["top"] + 1
           for n in big):
        return False  # printed over another line's text, as a fraction's denominator crossing the next choice
    return any(n["top"] < o["bottom"] - 1 and n["bottom"] > o["top"] + 1
               and (-1 <= first["x0"] - n["x1"] <= 4 or -1 <= n["x0"] - last["x1"] <= 2) for n in big)


def _stacked(c: dict, kind: str, chars: list[dict]) -> bool:
    """True if c is one number of a stacked fraction (1 over 4 printed small after "ANSWER:"): a
    character of the same size sits just beyond it, away from the base (below a lowered one, above
    a raised one), and has no larger character of its own beside it. Exponents or subscripts on
    consecutive lines of a list of choices each have their own base."""
    h = c["bottom"] - c["top"]
    for o in chars:
        if o is c or abs(o["size"] - c["size"]) > 0.1 or o["x0"] >= c["x1"] - 1 or o["x1"] <= c["x0"] + 1:
            continue
        gap = o["top"] - c["bottom"] if kind == "sub" else c["top"] - o["bottom"]
        if -1 <= gap <= h * 0.8 and not _has_own_base(o, chars):
            return True
    return False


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
        elif first["size"] <= 9.5 and "".join(c["text"] for c in run).isalnum() and "Cambria" not in first.get("fontname", ""):
            # Some PDFs write an exponent before its base (the 2 of √4², Set 4): find the base by
            # place. Only a raised run of digits or letters whose nearest neighbour on the left is
            # bigger and sits on the same line counts.
            left = [c for c in chars if c["text"].strip() and c is not first and c["x1"] <= first["x0"] + 1
                    and first["x0"] - c["x1"] <= 4 and c["top"] < first["bottom"] and c["bottom"] > first["top"]]
            near = min(left, key=lambda c: first["x0"] - c["x1"]) if left else None
            if (near is not None and _bigger_beside(first, near) and "Cambria" not in near.get("fontname", "")
                    and _center(first) < _center(near) - 1):
                base = near
        if base is not None and first["size"] <= base["size"] * 0.85:
            kind = None
            if _center(first) < _center(base) - 1 and not set("".join(c["text"] for c in run)) <= _HARMLESS_RAISED:
                kind = "sup"
            elif _center(first) > _center(base) + 1:
                kind = "sub"
            if kind and any(_stacked(c, kind, chars) for c in run):
                kind = None
            if kind == "sub" and "(" in run[-1]["text"]:
                # A state symbol whose letter is set in another size, as in H₂O(l) (Set 5): take
                # the rest of it, up to the ")", so it is kept together.
                stop = j + 4
                while j < min(stop, len(chars)) and -1 <= chars[j]["x0"] - chars[j - 1]["x1"] <= 3:
                    run.append(chars[j])
                    j += 1
                    if chars[j - 1]["text"] == ")":
                        break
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


def _plain_letters(text: str) -> str:
    """Equation-editor italic letters (𝑥, 𝑎, U+1D44E on) as plain ones, for raising or lowering."""
    out = []
    for ch in text:
        o = ord(ch)
        if 0x1D44E <= o <= 0x1D467:
            ch = "h" if o == 0x1D455 else chr(ord("a") + o - 0x1D44E)  # U+1D455 is unassigned (ℎ)
        elif 0x1D434 <= o <= 0x1D44D:
            ch = chr(ord("A") + o - 0x1D434)
        elif ch == "ℎ":
            ch = "h"
        out.append(ch)
    return "".join(out)


def to_subscript(text: str) -> str | None:
    """Text in Unicode subscript characters, or None if any character has none (q, A, ...)."""
    text = _plain_letters(text.replace(" ", ""))
    if not text or any(ch not in _SUB for ch in text):
        return None
    return "".join(_SUB[ch] for ch in text)


_STATE = re.compile(r"\((aq|g|s|l)\)?$", re.IGNORECASE)  # the ")" may print as its own run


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
    text = _plain_letters(text.replace(" ", ""))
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
        if "mapped_from" in c:
            kind = "mapped"
        elif t.startswith("(cid:") or "\ufffd" in t or (_is_private(t) and not set(t) & _WINGDINGS_ARROWS):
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
    """Marks whose middle lies in the box, so a subscript just above a question's first line
    (the previous question's answer) isn't counted as part of it."""
    return [m for m in marks if m.x1 >= x0 - slack and m.x0 <= x1 + slack
            and top - slack <= (m.top + m.bottom) / 2 <= bottom + slack]


_SPACES = re.compile(r"\s+")


def squash(text: str) -> str:
    return _SPACES.sub("", text)

@dataclass
class Radical:
    """A square root sign drawn with lines (Sets 1 to 6): a tick, a long upstroke and a bar."""
    x0: float  # left edge of the sign
    x1: float  # right edge of the sign, where the radicand starts
    top: float  # the bar
    bottom: float
    bar_x1: float  # right end of the bar
    parts: list  # the line objects that draw it


def _pts(o: dict) -> list[tuple[float, float]]:
    if o.get("pts"):
        return [(float(x), float(y)) for x, y in o["pts"]]
    return [(o["x0"], o["top"]), (o["x1"], o["top"]), (o["x0"], o["bottom"]), (o["x1"], o["bottom"])]


def find_radicals(page) -> list[Radical]:
    """Root signs drawn as lines or curves (Sets 1 to 6): a tick and a stroke rising to the right,
    then a bar along the top. The stroke's lowest point is left of where it meets the bar, which
    tells a root apart from other drawn marks."""
    pieces, flats = [], []
    for o in list(page.lines) + list(page.curves) + list(page.rects):
        w, h = o["x1"] - o["x0"], o["bottom"] - o["top"]
        if h < 1.5 and w > 2:
            flats.append(o)  # a bar
        elif (o["object_type"] == "curve" or (w > 0.5 and h > 0.5)) and w < 60 and h < 40:
            pieces.append(o)
    clusters: list[list] = []
    for o in sorted(pieces, key=lambda o: o["x0"]):
        for c in clusters:
            if (o["x0"] <= c[0]["x1"] + 3 and o["x1"] >= c[0]["x0"] - 3
                    and o["top"] <= c[0]["bottom"] + 3 and o["bottom"] >= c[0]["top"] - 3):
                c[0] = {"x0": min(c[0]["x0"], o["x0"]), "x1": max(c[0]["x1"], o["x1"]),
                        "top": min(c[0]["top"], o["top"]), "bottom": max(c[0]["bottom"], o["bottom"])}
                c.append(o)
                break
        else:
            clusters.append([{k: o[k] for k in ("x0", "x1", "top", "bottom")}, o])
    out = []
    for box, *parts in clusters:
        h = box["bottom"] - box["top"]
        if not 6 <= h <= 30:
            continue
        pts = [pt for o in parts for pt in _pts(o)]
        top_pts = [x for x, y in pts if y <= box["top"] + 1]
        sign_x1 = min(top_pts)
        low_x = max(pts, key=lambda pt: pt[1])[0]
        if sign_x1 - box["x0"] < 3 or low_x >= sign_x1 - 0.5:
            continue
        bars = [f for f in flats if abs(f["top"] - box["top"]) <= 1.5 and sign_x1 - 2 <= f["x0"] <= sign_x1 + 2]
        bar_x1 = max(top_pts + [f["x1"] for f in bars])
        if bar_x1 - sign_x1 < 3:
            continue
        out.append(Radical(box["x0"], sign_x1, box["top"], box["bottom"], bar_x1, parts + bars))
    return out


_OPERATOR = re.compile(r"[\s+\-−–×÷/=]")


def _needs_parens(body: str) -> bool:
    """A radicand of more than one term needs parentheses, unless the PDF already prints them."""
    if body.startswith("(") and body.endswith(")") and body.count("(") == 1:
        return False
    return bool(_OPERATOR.search(body)) or "(cid:0)" in body  # Set 5's boxed minus sign


def _root_needs_parens(body: str) -> bool:
    """A radicand needs parentheses unless it is one number or one letter (with any exponent):
    √27, √x², but √(5x), √(72𝑎⁴𝑏³), √(x + 1), so the reader can tell where the root ends."""
    if body.startswith("(") and body.endswith(")") and body.count("(") == 1:
        return False
    if re.fullmatch(r"[\d.,]+", body):
        return False
    core = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱˣʸᵃᵇᶜᵈᵉᶠᵍʰʲᵏˡᵐᵒᵖʳˢᵗᵘᵛʷᶻ]+$", "", body)
    return len(core) != 1


def radicand_chars(rad: Radical, chars: list[dict]) -> list[dict]:
    """The printed characters under a radical's bar, left to right."""
    return sorted((c for c in chars if c["text"].strip() and c["x0"] >= rad.x1 - 1.5 and c["x1"] <= rad.bar_x1 + 1.5
                   and c["top"] >= rad.top - 2 and c["bottom"] <= rad.bottom + 3), key=lambda c: c["x0"])


def radical_text(rad: Radical, chars: list[dict]) -> str | None:
    """How a drawn root reads as text: √27, or √(5x) and √(x + 1) when the bar covers more than
    one number or letter, so the reader can tell where the root ends. None if nothing is printed under the bar."""
    under = radicand_chars(rad, chars)
    if not under:
        return None
    body = "".join(c["text"] for c in under)
    index = root_index(rad, chars)
    sign = _INDEXED[index["text"]] if index else "√"
    return f"{sign}({body})" if _root_needs_parens(_row_text(under)) else f"{sign}{body}"


_INDEXED = {"3": "∛", "4": "∜"}


def root_index(rad: Radical, chars: list[dict]) -> dict | None:
    """The small index printed in the crook of a drawn root, as the 3 of a cube root."""
    return next((c for c in chars if c["text"] in _INDEXED and c["size"] < 9 and rad.x0 - 2 <= c["x0"] <= rad.x1
                 and rad.top - 3 <= c["top"] <= (rad.top + rad.bottom) / 2), None)


def radical_signs(page, radicals: list[Radical]) -> tuple[list[dict], list[dict]]:
    """Characters to add to the page so its text shows each drawn root: a √ where the sign is
    drawn (∛ or ∜ with its small index, which is then dropped), and parentheses around a radicand
    of more than one term. Returns (added, dropped)."""
    added, dropped = [], []
    for rad in radicals:
        under = radicand_chars(rad, page.chars)
        if not under:
            continue
        index = root_index(rad, page.chars)
        if index is not None:
            dropped.append(index)
        first, last = under[0], under[-1]
        line = {k: first[k] for k in ("top", "bottom", "doctop", "upright", "size", "height") if k in first}
        blanks = [c["x1"] for c in page.chars if not c["text"].strip() and abs(_center(c) - _center(first)) <= 4
                  and rad.x0 - 6 <= c["x0"] and c["x1"] <= rad.x1 + 0.5]
        x0 = min(max([rad.x0] + blanks), rad.x1 - 0.5)
        before = sorted((c for c in page.chars if c["text"].strip() and abs(_center(c) - _center(first)) <= 4
                         and x0 - 14 <= c["x1"] <= x0 + 0.5), key=lambda c: c["x0"])
        prev2 = "".join(c["text"] for c in before[-2:])
        coefficient = bool(before) and before[-1]["text"][-1:].isdigit() and x0 - before[-1]["x1"] < 8
        # The sign reaches from a coefficient ("6√3", even where a blank is printed between) to its
        # radicand ("√(−x + 5)", not "√( −x + 5)"); the blanks in between are dropped.
        if coefficient:
            x0 = before[-1]["x1"] + 0.05
        x1 = first["x0"] - 0.05
        dropped += [c for c in page.chars if not c["text"].strip() and abs(_center(c) - _center(first)) <= 4
                    and c["x0"] >= min(x0, rad.x1) - 0.5 and c["x1"] <= first["x0"] + 0.5]
        sign = dict(first, **line, text=_INDEXED[index["text"]] if index else "√", x0=x0, x1=x1, width=x1 - x0,
                    fontname="Radical")
        added.append(sign)
        # Keep a word or a choice letter apart from the root ("Evaluate √…", "Z) √42"); a coefficient
        # stays attached ("2√7", "5x√x").
        if len(prev2) == 2 and (prev2.isalpha() or (prev2[1] == ")" and prev2[0] in "WXYZ")):
            added.append(dict(first, **line, text=" ", x0=x0 - 0.2, x1=x0 - 0.1, width=0.1, fontname="Radical"))
        if _root_needs_parens(_row_text(under)):
            added.append(dict(first, **line, text="(", x0=x1 + 0.01, x1=x1 + 0.02, width=0.01, fontname="Radical"))
            added.append(dict(last, **line, text=")", x0=last["x1"] + 0.1, x1=last["x1"] + 0.2, width=0.1, fontname="Radical"))
    return added, dropped


def _row_text(row: list[dict]) -> str:
    """One numerator or denominator as text: raised smaller characters become superscripts."""
    base = max(c["bottom"] for c in row if c["size"] >= max(x["size"] for x in row) - 0.5)
    big = max(c["size"] for c in row)
    out = ""
    for i, c in enumerate(row):
        if i and c["x0"] - row[i - 1]["x1"] > 0.25 * c.get("size", 10):
            out += " "
        t = c["text"]
        if c["size"] < 0.85 * big and c["bottom"] < base - 0.2 * big:
            t = to_superscript(t) or t
        out += t
    return out.strip()


def _single_factor(t: str) -> bool:
    """A number (2, 0.5, 1,000), or one letter or root with any exponent (𝑥², √5, π)."""
    if re.fullmatch(r"[\d.,]+", t):
        return True
    core = re.sub(r"[⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻⁼⁽⁾ⁿⁱˣʸᵃᵇᶜᵈᵉᶠᵍʰʲᵏˡᵐᵒᵖʳˢᵗᵘᵛʷᶻ]+$", "", t)
    return len(core) == 1 or bool(re.fullmatch(r"√[\d.]+|√.", core))


def _runs_past(row: list[dict], chars: list[dict], x0: float, x1: float) -> bool:
    """True if the row's line goes on past the bar: a header or words above or below it, not a
    numerator or denominator."""
    tops = {round(c["top"], 1) for c in row}
    for o in chars:
        if not o["text"].strip() or not any(abs(o["top"] - t) < 0.6 for t in tops):
            continue
        mid = (o["x0"] + o["x1"]) / 2
        if (x0 - 6 <= o["x1"] and mid < x0 - 0.5) and o["x1"] <= x0 + 1:
            return True
        if (o["x0"] <= x1 + 6 and mid > x1 + 0.5) and o["x0"] >= x1 - 1:
            return True
    return False


_VULGAR = {"1/2": "½", "1/3": "⅓", "2/3": "⅔", "1/4": "¼", "3/4": "¾", "1/5": "⅕", "2/5": "⅖", "3/5": "⅗",
           "4/5": "⅘", "1/6": "⅙", "5/6": "⅚", "1/7": "⅐", "1/8": "⅛", "3/8": "⅜", "5/8": "⅝", "7/8": "⅞",
           "1/9": "⅑", "1/10": "⅒"}


def _small_fraction(n: str, d: str) -> str:
    """The fraction of a mixed number as one small fraction: ⅔, or ⁵⁄₁₂ where Unicode has no
    single character for it (John's choice, 2026-12-03)."""
    return _VULGAR.get(f"{n}/{d}") or f"{to_superscript(n)}\u2044{to_subscript(d)}"


def _is_variable(after: list[dict]) -> bool:
    """True if the characters after a fraction start with a variable (𝑥, x, πr²), not a word
    such as "cup": an equation-editor letter, or one plain letter not followed by more."""
    first = after[0]["text"]
    if not (len(first) == 1 and first.isalpha()):
        return False
    if _plain_letters(first) != first or first == "π":
        return True
    nxt = after[1] if len(after) > 1 else None
    return not (nxt and nxt["text"].isalpha() and nxt["x0"] - after[0]["x1"] < 0.15 * after[0]["size"])


def stacked_fractions(page) -> tuple[list[dict], list]:
    """Write a fraction printed as a numerator over a bar over a denominator as "a/b", in place.

    The numerator and denominator characters are blanked, and characters reading "a/b" (with
    parentheses around a part of more than one term, "(x + 2)/(x√2)") are returned to add on the
    line the bar sits on. Returns those characters and the bars used, so the fraction-bar check
    doesn't flag them again.
    """
    chars = [c for c in page.chars if c["text"].strip()]
    added, used = [], []
    for r in page.lines + page.rects:
        if r["bottom"] - r["top"] >= 2 or not 3 < r["x1"] - r["x0"] < 120:
            continue
        x0, x1, y = r["x0"], r["x1"], (r["top"] + r["bottom"]) / 2
        inside = [c for c in chars if c["x0"] >= x0 - 2 and c["x1"] <= x1 + 2]
        num = [c for c in inside if 0 <= r["top"] - c["bottom"] < 4 + 0.3 * c["size"]]
        den = [c for c in inside if 0 <= c["top"] - r["bottom"] < 4 + 0.3 * c["size"]]
        if not num or not den:
            continue
        # Each part is one row of text: everything on the numerator's and the denominator's line
        # within the bar (a superscript in the numerator rides along).
        ntop = max(c["bottom"] for c in num)
        num = [c for c in inside if c["bottom"] <= r["top"] + 0.5 and c["bottom"] >= ntop - 0.5 * num[0]["size"]]
        dtop = min(c["top"] for c in den)
        den = [c for c in inside if c["top"] >= r["bottom"] - 0.5 and c["top"] <= dtop + 0.6 * den[0]["size"]]
        if _runs_past(num, chars, x0, x1) or _runs_past(den, chars, x0, x1):
            continue
        num.sort(key=lambda c: c["x0"]); den.sort(key=lambda c: c["x0"])
        n, d = _row_text(num), _row_text(den)
        if not n or not d:
            continue
        # Bars wider than both parts by a lot are rules or table lines, not fraction bars.
        if max(num[-1]["x1"] - num[0]["x0"], den[-1]["x1"] - den[0]["x0"]) < 0.4 * (x1 - x0):
            continue
        if any("\ufffd" in c["text"] or c["text"].startswith("(cid:") for c in num + den):
            continue  # an unknown symbol: leave it for the mark scan to flag
        wrap = lambda t: f"({t})" if _needs_parens(t) else t
        # A denominator of more than one factor (5𝑥, 2√20) gets parentheses too: 12𝑦/(5𝑥).
        text = f"{wrap(n)}/{d if _single_factor(d) else '(' + d + ')' if not _needs_parens(d) else wrap(d)}"
        size = max(c["size"] for c in num + den)
        # The line the bar sits on: a character beside the bar whose box covers it.
        beside = [c for c in chars if c not in num and c not in den and c["top"] - 1 <= y <= c["bottom"] + 1
                  and (abs(c["x1"] - x0) < 40 or abs(c["x0"] - x1) < 40)]
        a0, a1 = x0, x1
        if beside:
            ref = min(beside, key=lambda c: min(abs(c["x1"] - x0), abs(c["x0"] - x1)))
            top, bottom, size = ref["top"], ref["bottom"], ref["size"]
            before = max((c for c in beside if c["x1"] <= x0 + 1), key=lambda c: c["x1"], default=None)
            after = sorted((c for c in beside if c["x0"] >= x1 - 1), key=lambda c: c["x0"])
            if (before is not None and before["text"].isdigit() and x0 - before["x1"] < 0.6 * size
                    and n.isdigit() and d.isdigit()):
                # A mixed number (6 2/3): one small fraction joined to the whole number, 6⅔.
                text = _small_fraction(n, d)
                a0 = before["x1"] + 0.01
            elif after and after[0]["x0"] - x1 < size and _is_variable(after):
                # A fraction in front of a letter multiplies it: (3/4)x, not 3/4 x.
                text = f"({text})"
                a1 = after[0]["x0"] - 0.01
        else:
            base = y + 0.25 * size
            top, bottom = base - 0.68 * size, base + 0.32 * size
        step = (a1 - a0) / max(len(text), 1)
        for k, ch in enumerate(text):
            a = a0 + k * step
            added.append(dict(num[0], text=ch, x0=a, x1=a + step * 0.98, width=step * 0.98, top=top, bottom=bottom,
                              doctop=num[0]["doctop"] + (top - num[0]["top"]), size=size,
                              y0=page.height - bottom, y1=page.height - top, fontname="Fraction"))
        for c in num + den:
            c["text"] = ""
        used.append(r)
    return added, used


def glyph_roots(page) -> list[dict]:
    """Root signs printed as characters, in place, and parentheses to add (Sets 4 and 8).

    - A small 3 or 4 printed in the sign's crook is its index: the sign becomes ∛ or ∜ and the
      index is blanked ("∜3⁴", not "√⁴3⁴").
    - A bar drawn from the sign's right edge covers the radicand; one of more than one number
      or letter gets parentheses, as drawn roots do ("√(x−4)", "√(2𝑏)").
    Returns the "(" and ")" characters to add.
    """
    added = []
    rules = [o for o in page.rects + page.lines if o["bottom"] - o["top"] < 1.5 and o["x1"] - o["x0"] >= 3]
    chars = page.chars
    for c in chars:
        if c["text"] != "√":
            continue
        for ix in chars:
            if (ix["text"] in _INDEXED and ix.get("size", 0) < 0.75 * c.get("size", 0)
                    and c["x0"] - 1 <= (ix["x0"] + ix["x1"]) / 2 <= c["x0"] + 0.6 * (c["x1"] - c["x0"])
                    and ix["bottom"] <= c["bottom"] - 2 and ix["top"] >= c["top"] - 6):
                c["text"] = _INDEXED[ix["text"]]
                ix["text"] = ""
                break
        bar = next((o for o in rules if abs(o["x0"] - c["x1"]) <= 1.5 and abs(o["top"] - c["top"]) <= 3), None)
        if bar is None:
            continue
        under = sorted((x for x in chars if x["text"].strip() and x is not c and x["x0"] >= bar["x0"] - 0.5
                        and x["x1"] <= bar["x1"] + 1 and abs(_center(x) - _center(c)) <= 4), key=lambda x: x["x0"])
        while under and under[-1]["text"] == "|":  # an absolute value bar printed under the root's bar
            under = under[:-1]
        if under and _root_needs_parens(_row_text(under)):
            first, last = under[0], under[-1]
            added.append(dict(first, text="(", x0=first["x0"] - 0.02, x1=first["x0"] - 0.01, width=0.01, fontname="Radical"))
            added.append(dict(last, text=")", x0=last["x1"] + 0.01, x1=last["x1"] + 0.02, width=0.01, fontname="Radical"))
    return added


def find_drawn(page, skip: list | None = None) -> list[Mark]:
    """Math drawn as vector graphics instead of text: a cluster of slanted lines or curves,
    such as a square root sign drawn as a tick and a bar. Straight horizontal or vertical
    rules (underlines, fraction bars, table borders) are left out."""
    skip_ids = {id(o) for o in skip or []}
    objs = []
    for o in list(page.lines) + list(page.curves):
        if id(o) in skip_ids:
            continue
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
