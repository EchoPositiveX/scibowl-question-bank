"""Chosen article links (QB-42).

links/sources.yaml is the approved source list: each source's display name, how its pages teach,
and the hosts its links may point to. links/<level>/<set>.yaml gives questions of one set their links:

    source: Who or what picked these, and when
    picked_by: ai
    reviewed: false
    questions:
      ms-set11-ms-7a-q01-tossup:
        start:                 # the most direct explanation, easiest to read first
          - {title: Sedimentary Rocks, source: ck12, url: "https://flexbooks.ck12.org/..."}
        deeper: []             # beyond the question, or harder good matches
        wikipedia:
          - {title: Ripple marks, url: "https://en.wikipedia.org/wiki/Ripple_marks"}
        fit: good              # for review only, not published
        note: Why these links  # for review only, not published

A question in the file needs at least one Start here or Wikipedia link (a few questions have no
teaching page, only Wikipedia). A link to a host outside the approved
sources, an unknown source, or an ID that matches no question stops the parse. Questions not in a
links file have no `links` field, and the website falls back to a search.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

import yaml

from . import REPO_ROOT

DEFAULT_DIR = REPO_ROOT / "links"
PICKED_BY = ("ai", "human")
FITS = ("strong", "good", "partial", "weak")
KINDS = ("teaches", "explains", "reference")
ROWS = ("start", "deeper")
MAX_PER_ROW = 3
MAX_WIKIPEDIA = 2


class LinksError(ValueError):
    """A links file is malformed or doesn't match the questions."""


@dataclass
class Source:
    id: str
    name: str
    kind: str
    hosts: tuple[str, ...]


@dataclass
class SetLinks:
    level: str
    set: str
    picked_by: str
    reviewed: bool
    questions: dict[str, dict]   # id -> {"start": [...], "deeper": [...], "wikipedia": [...]}
    file: Path
    used: set[str] = field(default_factory=set)


@dataclass
class Links:
    sources: dict[str, Source] = field(default_factory=dict)
    sets: dict[tuple[str, str], SetLinks] = field(default_factory=dict)


def load_sources(path: Path) -> dict[str, Source]:
    data = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    entries = data.get("sources")
    if not isinstance(entries, dict) or not entries:
        raise LinksError(f"{path}: 'sources' must map source IDs to their name, kind and hosts")
    sources, seen_hosts = {}, {}
    for sid, entry in entries.items():
        if not isinstance(entry, dict) or not entry.get("name") or not entry.get("hosts"):
            raise LinksError(f"{path}: source '{sid}' needs a name and hosts")
        if entry.get("kind") not in KINDS:
            raise LinksError(f"{path}: source '{sid}' kind must be one of {KINDS}")
        for host in entry["hosts"]:
            if host in seen_hosts:
                raise LinksError(f"{path}: host {host} is listed under both {seen_hosts[host]} and {sid}")
            seen_hosts[host] = sid
        sources[sid] = Source(sid, str(entry["name"]), entry["kind"], tuple(entry["hosts"]))
    if "wikipedia" not in sources:
        raise LinksError(f"{path}: the source list must include wikipedia")
    return sources


def _check_url(where: str, url, source: Source) -> str:
    if not isinstance(url, str):
        raise LinksError(f"{where}: url must be text")
    parts = urlsplit(url)
    if parts.scheme not in ("https", "http") or not parts.hostname:
        raise LinksError(f"{where}: {url} is not a web address")
    if parts.username or parts.password or parts.port:
        raise LinksError(f"{where}: {url} must not carry a user name or port")
    if parts.hostname not in source.hosts:
        raise LinksError(f"{where}: {url} is not on an approved host for {source.id} ({', '.join(source.hosts)})")
    return url


def _link(where: str, item, sources: dict[str, Source], source_id: str | None = None) -> dict:
    if not isinstance(item, dict):
        raise LinksError(f"{where}: each link needs a title and url")
    allowed = {"title", "url"} | (set() if source_id else {"source"})
    unknown = set(item) - allowed
    if unknown:
        raise LinksError(f"{where}: unknown link keys {sorted(unknown)}")
    title = item.get("title")
    if not isinstance(title, str) or not title.strip():
        raise LinksError(f"{where}: each link needs a title")
    sid = source_id or item.get("source")
    if sid not in sources:
        raise LinksError(f"{where}: unknown source '{sid}' (add it to links/sources.yaml first)")
    if not source_id and sid == "wikipedia":
        raise LinksError(f"{where}: Wikipedia links go in the wikipedia list")
    source = sources[sid]
    url = _check_url(where, item.get("url"), source)
    out = {"title": title.strip(), "source": source.name, "url": url}
    return out if not source_id else {"title": out["title"], "url": url}


def load_set(path: Path, sources: dict[str, Source]) -> SetLinks:
    path = Path(path)
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    unknown = set(data) - {"source", "picked_by", "reviewed", "questions"}
    if unknown:
        raise LinksError(f"{path}: unknown top-level keys {sorted(unknown)}")
    picked_by = data.get("picked_by", "ai")
    if picked_by not in PICKED_BY:
        raise LinksError(f"{path}: 'picked_by' must be one of {PICKED_BY}")
    if not isinstance(data.get("reviewed", False), bool):
        raise LinksError(f"{path}: 'reviewed' must be true or false")
    level, set_name = path.parent.name, path.stem
    prefix = f"{level}-{set_name}-"
    questions = {}
    for qid, entry in (data.get("questions") or {}).items():
        where = f"{path}: {qid}"
        if not str(qid).startswith(prefix):
            raise LinksError(f"{path}: {qid} is not a question of {level}/{set_name}")
        if not isinstance(entry, dict):
            raise LinksError(f"{where}: needs start, deeper and wikipedia lists")
        unknown = set(entry) - {*ROWS, "wikipedia", "fit", "note"}
        if unknown:
            raise LinksError(f"{where}: unknown keys {sorted(unknown)}")
        if "fit" in entry and entry["fit"] not in FITS:
            raise LinksError(f"{where}: fit must be one of {FITS}")
        links = {}
        for row in ROWS:
            items = entry.get(row) or []
            if not isinstance(items, list) or len(items) > MAX_PER_ROW:
                raise LinksError(f"{where}: {row} must be a list of at most {MAX_PER_ROW} links")
            links[row] = [_link(f"{where} {row}", i, sources) for i in items]
        wiki = entry.get("wikipedia") or []
        if not isinstance(wiki, list) or len(wiki) > MAX_WIKIPEDIA:
            raise LinksError(f"{where}: wikipedia must be a list of at most {MAX_WIKIPEDIA} links")
        links["wikipedia"] = [_link(f"{where} wikipedia", i, sources, "wikipedia") for i in wiki]
        if not links["start"] and not links["wikipedia"]:
            raise LinksError(f"{where}: needs at least one Start here or Wikipedia link")
        if links["deeper"] and not links["start"]:
            raise LinksError(f"{where}: has Go deeper links but no Start here link")
        urls = [link["url"] for row in links.values() for link in row]
        if len(set(urls)) != len(urls):
            raise LinksError(f"{where}: lists the same link twice")
        questions[str(qid)] = links
    return SetLinks(level, set_name, picked_by, data.get("reviewed", False), questions, path)


def load(directory: Path = DEFAULT_DIR) -> Links:
    """The source list and every set's links under directory. A missing folder means no links."""
    directory = Path(directory)
    sources_path = directory / "sources.yaml"
    if not sources_path.exists():
        return Links()
    sources = load_sources(sources_path)
    sets = {}
    for path in sorted(directory.glob("*/*.yaml")):
        sl = load_set(path, sources)
        sets[(sl.level, sl.set)] = sl
    return Links(sources, sets)


def apply(question: dict, links: Links | None) -> dict:
    """Add question["links"] if its set's links file lists it. Returns the question."""
    if links is None:
        return question
    sl = links.sets.get((question["source"]["level"], question["source"]["set"]))
    if sl is None or question["id"] not in sl.questions:
        return question
    sl.used.add(question["id"])
    chosen = sl.questions[question["id"]]
    question["links"] = {row: [dict(link) for link in chosen[row]] for row in (*ROWS, "wikipedia")}
    question["links"].update(source=sl.picked_by, reviewed=sl.reviewed)
    return question
