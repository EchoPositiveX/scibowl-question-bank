"""Tests for chosen article links (QB-42)."""

import shutil
import textwrap

import pytest

from scibowl_qb import RAW_DIR
from scibowl_qb import links as lk
from scibowl_qb import parse
from scibowl_qb.convert import to_question
from scibowl_qb.extract import extract_round
from scibowl_qb.validate import validate_question_set

QID = "ms-set11-ms-7a-q01-tossup"
GOOD = f"""\
questions:
  {QID}:
    start:
      - {{title: Sedimentary Rocks, source: ck12, url: "https://flexbooks.ck12.org/cbook/x/"}}
    deeper:
      - {{title: Ripple mark, source: britannica, url: "https://www.britannica.com/science/ripple-mark"}}
    wikipedia:
      - {{title: Paleocurrent, url: "https://en.wikipedia.org/wiki/Paleocurrent"}}
    fit: good
    note: Teaches how sedimentary rocks form.
"""


def make_dir(tmp_path, set_text):
    shutil.copy(lk.DEFAULT_DIR / "sources.yaml", tmp_path / "sources.yaml")
    (tmp_path / "ms").mkdir(exist_ok=True)
    (tmp_path / "ms" / "set11.yaml").write_text(textwrap.dedent(set_text), encoding="utf-8")
    return tmp_path


def question(qid=QID, set_name="set11"):
    return {"id": qid, "source": {"level": "ms", "set": set_name}}


def test_links_are_published_with_source_names(tmp_path):
    q = lk.apply(question(), lk.load(make_dir(tmp_path, GOOD)))
    assert q["links"] == {
        "start": [{"title": "Sedimentary Rocks", "source": "CK-12", "url": "https://flexbooks.ck12.org/cbook/x/"}],
        "deeper": [{"title": "Ripple mark", "source": "Britannica", "url": "https://www.britannica.com/science/ripple-mark"}],
        "wikipedia": [{"title": "Paleocurrent", "url": "https://en.wikipedia.org/wiki/Paleocurrent"}],
        "source": "ai", "reviewed": False}


def test_questions_without_links_are_left_alone(tmp_path):
    links = lk.load(make_dir(tmp_path, GOOD))
    assert "links" not in lk.apply(question("ms-set11-ms-7a-q02-tossup"), links)
    assert "links" not in lk.apply(question("ms-set01-m-round01-q01-tossup", "set01"), links)


@pytest.mark.parametrize("bad, message", [
    ('url: "https://flexbooks.ck12.org/cbook/x/"', 'url: "https://example.com/x"'),
    ("source: ck12", "source: myblog"),
    ("    deeper:\n", "    deeper:\n      - {title: Again, source: ck12, url: \"https://flexbooks.ck12.org/cbook/x/\"}\n"),
    ('https://en.wikipedia.org/wiki/Paleocurrent', "https://de.wikipedia.org/wiki/Paleocurrent"),
    ("fit: good", "fit: great"),
    (f"  {QID}:", "  ms-set12-ms-7a-q01-tossup:"),
])
def test_bad_links_stop_the_load(tmp_path, bad, message):
    with pytest.raises(lk.LinksError):
        lk.load(make_dir(tmp_path, GOOD.replace(bad, message, 1)))


def test_a_question_needs_a_start_link_before_go_deeper(tmp_path):
    text = GOOD.replace('      - {title: Sedimentary Rocks, source: ck12, url: "https://flexbooks.ck12.org/cbook/x/"}\n', "")
    with pytest.raises(lk.LinksError, match="Start here"):
        lk.load(make_dir(tmp_path, text.replace("    start:\n", "    start: []\n")))


def test_wikipedia_only_is_allowed_when_nothing_teaches_it(tmp_path):
    text = f"questions:\n  {QID}:\n    start: []\n    deeper: []\n    wikipedia:\n      - {{title: Circle, url: \"https://en.wikipedia.org/wiki/Circle\"}}\n"
    q = lk.apply(question(), lk.load(make_dir(tmp_path, text)))
    assert q["links"]["start"] == [] and q["links"]["wikipedia"][0]["title"] == "Circle"
    with pytest.raises(lk.LinksError, match="Start here or Wikipedia"):
        lk.load(make_dir(tmp_path, f"questions:\n  {QID}:\n    start: []\n"))


def test_unapproved_host_names_the_source(tmp_path):
    with pytest.raises(lk.LinksError, match="approved host"):
        lk.load(make_dir(tmp_path, GOOD.replace("https://www.britannica.com/", "https://britannica.example.com/")))


def test_repo_set11_links_load_and_round_7_validates():
    links = lk.load()
    set11 = links.sets[("ms", "set11")]
    assert len(set11.questions) >= 46
    questions = [lk.apply(to_question(rq), links) for rq in extract_round(RAW_DIR / "ms/set11/MS_7A.pdf", RAW_DIR)]
    assert all("links" in q for q in questions)
    assert validate_question_set({"schema_version": 1, "generator": "test", "questions": questions}) == []


def test_parse_stops_on_links_for_a_missing_question(tmp_path):
    links_dir = tmp_path / "links"
    shutil.copytree(lk.DEFAULT_DIR, links_dir)
    path = links_dir / "ms" / "set11.yaml"
    extra = ("  ms-set11-ms-7a-q99-tossup:\n    start:\n"
             '      - {title: X, source: ck12, url: "https://flexbooks.ck12.org/cbook/x/"}\n')
    path.write_text(path.read_text(encoding="utf-8") + extra, encoding="utf-8")
    code = parse.main(["--level", "ms", "--set", "set11", "--round", "MS_7A", "--no-images",
                       "--out", str(tmp_path / "out"), "--links", str(links_dir)])
    assert code == 1
