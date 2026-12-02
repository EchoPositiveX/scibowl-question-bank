"""Scan every round PDF for printed math that flat text can lose, and list where it lands.

    python -m scibowl_qb.math_scan                    # every set, against output/questions.json
    python -m scibowl_qb.math_scan --set set01 --out scan.csv

Each row is one mark (see marks.py) in one question part, with the question's current
text status, so every superscript, subscript, root, arrow or symbol code in the PDFs is
accounted for: either the text shows it, or the question shows images instead.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from . import RAW_DIR, REPO_ROOT
from .extract import extract_round
from .validate import slugify


def _scan_pdf(pdf: str) -> list[dict]:
    rows = []
    for rq in extract_round(Path(pdf), RAW_DIR):
        qid = f"{rq.level}-{rq.set}-{slugify(rq.round)}-q{rq.number:02d}-{rq.part}"
        for part, marks in rq.marks.items():
            for m in marks:
                rows.append({"id": qid, "set": rq.set, "round": rq.round, "number": rq.number,
                             "qpart": rq.part, "where": part, "kind": m.kind, "mark": m.describe(),
                             "chars": m.text})
    return rows


def scan(sets: list[str] | None = None, level: str = "ms") -> list[dict]:
    pdfs = sorted(str(p) for p in (RAW_DIR / level).glob("set*/*.pdf")
                  if sets is None or p.parent.name in sets)
    rows: list[dict] = []
    with ProcessPoolExecutor() as ex:
        for r in ex.map(_scan_pdf, pdfs):
            rows.extend(r)
    return rows


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--set", action="append", dest="sets")
    ap.add_argument("--questions", default=str(REPO_ROOT / "output" / "questions.json"))
    ap.add_argument("--out", default=str(REPO_ROOT / "output" / "math_scan.csv"))
    args = ap.parse_args(argv)

    rows = scan(args.sets)
    qs = {q["id"]: q for q in json.load(open(args.questions, encoding="utf-8"))["questions"]}
    for r in rows:
        q = qs.get(r["id"])
        r["text_status"] = q["quality"]["text_status"] if q else "missing"
        r["flags"] = " ".join(q["quality"]["flags"]) if q else ""
        if q:
            src = q["question"] if r["where"] == "question" else q["answer"]
            r["text"] = src.get("raw") or src["text"] if r["where"] == "answer" else src["text"]
            if r["where"] == "question" and q.get("choices"):
                r["text"] += " | " + " | ".join(f"{k}) {v['text']}" for k, v in q["choices"].items())
        else:
            r["text"] = ""
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()) if rows else ["id"])
        w.writeheader()
        w.writerows(rows)

    shown = [r for r in rows if r["text_status"] == "auto"]
    by = Counter((r["set"], r["kind"]) for r in shown)
    kinds = sorted({k for _, k in by})
    print(f"{len(rows)} marks, {len(shown)} in questions shown as parsed text "
          f"({len({r['id'] for r in shown})} questions). Wrote {out}")
    print("set    " + " ".join(f"{k:>7}" for k in kinds))
    for s in sorted({s for s, _ in by}):
        print(f"{s:6} " + " ".join(f"{by[(s, k)]:>7}" for k in kinds))
    return 0


if __name__ == "__main__":
    sys.exit(main())
