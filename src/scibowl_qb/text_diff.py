"""Compare two parses question by question, to check a parser change touches only what it should.

    python -m scibowl_qb.text_diff old/questions.json new/questions.json --out diff.json

Every question whose question text, choices, answer, flags or text status changed is listed
with old and new values. Pass --expect-marks sup (or sub, root, ...) with --scan to label each
change "expected" when the PDF has that kind of mark in the changed part, so anything
labelled "unexpected" is a parser bug to look at before review.
"""

from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict


def _fields(q: dict) -> dict[str, str]:
    out = {"question": q["question"]["text"], "answer": q["answer"].get("raw") or q["answer"]["text"],
           "answer_text": q["answer"]["text"], "status": q["quality"]["text_status"],
           "flags": " ".join(q["quality"]["flags"])}
    for k, v in (q.get("choices") or {}).items():
        out[f"choice {k}"] = v["text"]
    for key in ("accept", "do_not_accept"):
        if q["answer"].get(key):
            out[key] = " | ".join(q["answer"][key])
    return out


def diff(old: dict, new: dict, marks: dict[str, set[str]] | None = None, expect: set[str] | None = None) -> list[dict]:
    olds = {q["id"]: q for q in old["questions"]}
    news = {q["id"]: q for q in new["questions"]}
    rows = []
    for qid in sorted(olds.keys() | news.keys()):
        if qid not in olds or qid not in news:
            rows.append({"id": qid, "changes": {"presence": ["missing" if qid not in olds else "present",
                                                              "missing" if qid not in news else "present"]},
                         "expected": False})
            continue
        a, b = _fields(olds[qid]), _fields(news[qid])
        changes = {k: [a.get(k, ""), b.get(k, "")] for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)}
        if not changes:
            continue
        expected = None
        if marks is not None:
            kinds = marks.get(qid, set())
            parts = {"answer" if k in ("answer", "answer_text", "accept", "do_not_accept") else
                     "question" if k == "question" or k.startswith("choice") else "meta" for k in changes}
            expected = all(p == "meta" or any(f"{p}:{e}" in kinds for e in expect) for p in parts)
        rows.append({"id": qid, "changes": changes, "expected": expected})
    return rows


def load_marks(scan_csv: str) -> dict[str, set[str]]:
    marks: dict[str, set[str]] = defaultdict(set)
    with open(scan_csv, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            marks[r["id"]].add(f"{r['where']}:{r['kind']}")
    return marks


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--scan", help="math_scan CSV, to label changes as expected or not")
    ap.add_argument("--expect-marks", default="sup", help="comma separated mark kinds this change should touch")
    ap.add_argument("--out", default="text_diff.json")
    args = ap.parse_args(argv)
    marks = load_marks(args.scan) if args.scan else None
    rows = diff(json.load(open(args.old, encoding="utf-8")), json.load(open(args.new, encoding="utf-8")),
                marks, set(args.expect_marks.split(",")))
    json.dump(rows, open(args.out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    by_set = Counter((r["id"].split("-")[1], r["expected"]) for r in rows)
    print(f"{len(rows)} questions changed. Wrote {args.out}")
    for s in sorted({s for s, _ in by_set}):
        print(f"  {s}: {by_set[(s, True)]} expected, {by_set[(s, False)]} unexpected, {by_set[(s, None)]} unlabelled")
    return 0


if __name__ == "__main__":
    sys.exit(main())
