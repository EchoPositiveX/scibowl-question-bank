# Chosen article links (QB-42)

Each question can get a few links that teach the topic behind it, shown on the website in a "Look it up" box after the answer:

- **Start here**: the page that most directly explains why the answer is right, at about grade 10 reading or easier. Ties go to the page that teaches better, then the easier read. When nothing easy exists, the most direct page still goes here.
- **Go deeper**: pages that go beyond the question, or good matches that are harder to read, for advanced students. Shown to everyone.
- **Wikipedia**: one or two articles, always last.

The website shows titles and source names only, with no reading levels.

## Files

- `sources.yaml` is the approved source list: display name, how its pages teach (`teaches`, `explains` or `reference`) and the hosts its links may use. A link to any other host stops the parse, so adding a site means adding it here first (and to the workspace's allowed domains).
- `<level>/<set>.yaml` holds one set's links. A set can be filled round by round; questions not listed get no `links` field, and the website falls back to a search.

```yaml
source: Who or what picked these, and when
picked_by: ai          # or human
reviewed: false        # true once John has checked the set
questions:
  ms-set11-ms-7a-q01-tossup:
    start:
      - {title: "Sedimentary Rocks", source: ck12, url: "https://flexbooks.ck12.org/..."}
    deeper: []
    wikipedia:
      - {title: "Paleocurrent", url: "https://en.wikipedia.org/wiki/Paleocurrent"}
    fit: good          # strong, good, partial or weak; review only, not published
    note: "Why these links, and how well they teach it; review only, not published"
```

- Every question listed needs at least one Start here link, or only Wikipedia when no approved page teaches it (Go deeper needs a Start here link); rows hold at most three links, Wikipedia at most two, and a link can't appear twice.
- Store the final address of each page (after redirects). QB-43 will recheck them monthly.

## How links are picked

Claude picks them from the approved sources, then opens every page to check it loads, is the page named, and covers the topic of the question. Store only links that passed. John reviews each set, then `reviewed` becomes true.
