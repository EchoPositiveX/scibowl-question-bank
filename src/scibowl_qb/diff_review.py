"""Build the data for a review page of every question a parser change touched (QB-45 to QB-51).

    python -m scibowl_qb.diff_review diff.json new/questions.json --images new/images --out review/

Writes review/data/<set>.json, one file per set, each question with its whole-question image
(scaled down, as a data URI), and for every changed field the old and new text with the
differences marked. The page itself (review/index.html) is kept beside this script's output by
the person publishing it; this module only prepares the data.
"""

from __future__ import annotations

import argparse
import base64
import difflib
import io
import json
import sys
from collections import defaultdict
from pathlib import Path

from PIL import Image

FIELD_LABELS = {"question": "Question", "answer": "Answer (as printed)", "answer_text": "Answer",
                "accept": "Also accept", "do_not_accept": "Do not accept", "flags": "Flags",
                "status": "Shown as"}


def segments(old: str, new: str) -> list[list[str]]:
    """[op, text] runs: "=" same, "-" only in old, "+" only in new."""
    out: list[list[str]] = []
    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    for op, a0, a1, b0, b1 in sm.get_opcodes():
        if op == "equal":
            out.append(["=", old[a0:a1]])
        else:
            if a1 > a0:
                out.append(["-", old[a0:a1]])
            if b1 > b0:
                out.append(["+", new[b0:b1]])
    return out


def image_uri(path: Path, width: int = 900) -> str | None:
    if not path.exists():
        return None
    im = Image.open(path).convert("L")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im = im.quantize(16)
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def build(diff_rows: list[dict], questions: dict, images: Path, out: Path) -> dict[str, int]:
    by_set: dict[str, list[dict]] = defaultdict(list)
    for r in diff_rows:
        q = questions.get(r["id"])
        if not q:
            continue
        src = q["source"]
        fields = []
        for key, (old, new) in r["changes"].items():
            if key == "answer_text" and "answer" in r["changes"]:
                continue  # the printed answer already shows the change
            label = FIELD_LABELS.get(key) or key.replace("choice ", "Choice ")
            fields.append({"label": label, "old": old, "new": new, "diff": segments(old, new)})
        entire = q["images"].get("entire")
        by_set[src["set"]].append({
            "id": r["id"], "set": src["set"], "round": src["round"], "round_number": src.get("round_number"),
            "number": q["number"], "part": q["part"], "pdf": src["pdf"], "page": src["page"],
            "status": q["quality"]["text_status"], "expected": r.get("expected"),
            "image": image_uri(images / entire) if entire else None, "fields": fields,
        })
    (out / "data").mkdir(parents=True, exist_ok=True)
    counts = {}
    for s, items in sorted(by_set.items()):
        items.sort(key=lambda x: (x["round_number"] or 0, x["round"], x["number"], x["part"] != "tossup"))
        (out / "data" / f"{s}.json").write_text(json.dumps(items), encoding="utf-8")
        counts[s] = len(items)
    (out / "data" / "index.json").write_text(json.dumps(counts), encoding="utf-8")
    return counts


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("diff")
    ap.add_argument("questions")
    ap.add_argument("--images", required=True)
    ap.add_argument("--out", required=True)
    args = ap.parse_args(argv)
    qs = {q["id"]: q for q in json.load(open(args.questions, encoding="utf-8"))["questions"]}
    counts = build(json.load(open(args.diff, encoding="utf-8")), qs, Path(args.images), Path(args.out))
    print(f"{sum(counts.values())} questions in {len(counts)} sets: {counts}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
