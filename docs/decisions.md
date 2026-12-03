# Decisions

Newest first. Each entry: date, decision, and why if it isn't obvious.

## 2026-12-03: Reviewed transcriptions clear stale parser notes (QB-53)

- When a transcription is reviewed, the parser's notes about the text it replaced are removed (the list is `PARSED_TEXT_NOTES` in `transcriptions.py`, and `PARSED_CHOICE_NOTES` when the transcription gives the choices). "Corrected: ..." notes and notes about the subject stay. Unreviewed transcriptions keep every note, since the site still shows their images.

## 2026-12-03: Clearer fractions and roots in plain text (QB-52)

- A fraction in front of a letter is written (3/4)x, a root over more than one number or letter √(2𝑏), and a mixed number with one small fraction, 6⅔% (⁵⁄₁₂ where Unicode has no single character). Plain "6 2/3%" and "√2𝑏" were hard to read on the site (John, 2026-12-03, after seeing site screenshots).
- Math fixed by hand at the end (the end list) is typed into `corrections.yaml` as verified text. Set 5's blank boxes are minus signs. A power or subscript with no Unicode form is written x^(3/2) or P_T in plain text, and a question that needs real layout (a matrix, subscripts on letters) also gets LaTeX so the site typesets it (John checked these on site screenshots, 2026-12-03). Questions whose PDF prints a blank picture stay flagged.
- Reviewed transcriptions write powers in their `text` as Unicode too (x², log₅); a power with no Unicode form, such as x^(1/2), stays as written. 2⁴ˣ keeps Unicode's raised x, though it sits a little low in some fonts (John's choice).

## 2026-12-02: Printed math in question text (QB-52)

- Question text must read exactly as the PDF prints it. Exponents, charges and subscripts are written with Unicode superscript and subscript characters (2³, PO₄³⁻), not ^ or LaTeX, so plain text stays readable everywhere.
- Fixed one kind of math at a time across all 16 sets rather than one set at a time, because each parser fix covers every set. QB-45 to QB-51 are folded into QB-52: a scan of every PDF found the same problems in Sets 6 to 16.
- Every batch: parse old and new, diff every question, treat any change outside the kind being fixed as a bug, then John reviews only the changed questions beside their PDF images. Approved questions become regression tests. Each batch is released on its own.
- Math the text can't show yet (drawn roots, pictures, symbol codes, equation-editor fractions) is flagged needs_review now, so the site shows the image until its batch lands. Details and the waiting list: `docs/math-text.md`.
- Review pages show each question the way the website shows it (question, choices, answer, or a note that the site shows the printed image), and include only questions whose website view changes. Transcribed questions are left out, since the site shows their checked text (John, 2026-12-02).
- Questions too hard to fix cleanly in their batch are flagged, so the site shows the image, and listed in `docs/math-text.md` to be fixed by hand at the end. That includes Set 5's blank boxes, which the PDF itself prints as empty boxes where a minus sign belongs (John, 2026-12-02).
- A printed "(Solution: …)" stays out of `answer.text` (it is kept in `answer.raw`); a question whose only change is that its solution isn't shown counts as matching. Showing solutions on the site is website item WEB-114, not now (John, 2026-12-02).
- Math and chemistry subscripts (batches 2 and 3) were fixed and reviewed together, so the same rule covers log₃, x₁, V₁/n₁ and H₂O. Stacked fractions are left for their own pass (John, 2026-12-02); until then they stay flagged.

## 2026-12-02: Answer keys that look wrong

- Questions whose printed answer or wording looks wrong stay exactly as the PDF prints them. Each one goes in `docs/answer-key-review.md`, a running list with a total, for John to review. Only if he decides a key should change does it get a `corrections.yaml` entry. Misprinted answer letters (2026-11-29) are still fixed directly.

## 2026-12-01: Chosen article links (QB-42, website WEB-92)

- Each question can carry chosen links for the website's Look it up box, in three rows: **Start here** (one or two pages that most directly explain why the answer is right, at about a grade 10 reading level or easier; ties go to the page that teaches better, a lesson over a reference article, then the easier read), **Go deeper** (pages that go beyond the question, or good matches that are harder to read; only when they add something) and **Wikipedia** (one or two articles). Links are sorted by fit, not by source.
- Approved sources, in rough order of preference: CK-12 (middle school and high school FlexBooks), Khan Academy, OpenStax, The Physics Classroom, U.S. government science sites (NASA, USGS, NOAA, NIH genome.gov, EIA, DOE), IAU, CERN, HyperPhysics, Britannica, and Wikipedia. The list with each site's domains is `links/sources.yaml`; a link to any other site fails the parse.
- Links live in data files like tags and transcriptions: `links/<level>/<set>.yaml`, one entry per question. They are picked by Claude in a session with no API, every link is opened and checked for the topic before it goes in, and John reviews each set before the next. Set 11 is first.
- The website shows no reading levels or ratings; the reading level and page type are only used to sort.
- `links` is a new optional field, so `schema_version` stays 1. Questions in sets without a links file have no `links`, and the website falls back to its Wikipedia search (WEB-76).
- Links go bad over time; a monthly check (QB-43) is planned.

## 2026-11-30: Roadmap review

- John reviewed every Now and Later item. QB-12 and QB-11 were already done. QB-17, QB-18, QB-20, QB-03, QB-14, QB-15 and QB-33 are dropped (reasons in the roadmap's Done list). QB-13 (high school) and QB-30 (smaller images) are parked.
- QB-16 is reworded: difficulty comes first from where a round sits in its set (early rounds are round robin, middle rounds early elimination, the last rounds championship). Positions are scaled by each set's round count, since sets have from 10 to 17 rounds.
- New Later items: QB-39 (split the largest topics into subtopics), QB-40 (study guide per topic) and QB-41 (flashcard export per topic).
- Study guides follow the tagging approach: written by Claude in a session with no API, a couple of topics at a time, every fact traceable to a question's answer, and John reviews each batch before the next.

## 2026-11-29: Misprinted answer letters (QB-38)

- When the printed answer's text is exactly one of the choices but its letter is another (set 01 Round 18 toss-up 7 prints "X) LAVA DOMES" when lava domes is W), the text is trusted and the letter is fixed in `corrections.yaml`. All six found so far are typos in the DOE packets, and the science agrees with the text each time. `answer.raw` keeps the printed line.
- A new content check, `answer_choice_mismatch`, stops a release when this happens again. It only fires when the answer text matches another choice exactly (ignoring case, spacing, a final period and reading or pronunciation notes), so paraphrased answers ("IT DECREASES" for "Decreases") are not reported.

## 2026-11-25: KaTeX built into review pages (QB-34)

- The transcription review page embeds KaTeX (script, styles, fonts) instead of loading it from a CDN, so it renders the same in any viewer, offline too. Without its fonts, KaTeX's ≠ showed as a plain = or a box.
- KaTeX is vendored in `src/scibowl_qb/vendor/katex/` at the version the website uses (0.16.47). Only the woff2 fonts are kept (about 300 KB), which every current browser reads. When the website moves to a new KaTeX version, update the vendored copy too.

## 2026-11-25: Tagging sets 10 and 16 (QB-12)

- Second batch: ms/set10 (2016, 782 questions) and ms/set16 (2022, 324), both all text. Same approach as set 15: Claude tags from the text, and John checks only the 10 or so least certain tags.
- The Energy rule now covers every printed subject that is one of the six disciplines, so 2022 questions always keep their printed subject (a 2022 Chemistry question about humidity is chemistry and earth and space).
- General Science (set 10 has 102) has no 2022 subject. Its questions are tagged by what they ask about. After John's review: no new topics for what doesn't fit. Lab safety, the scientific method and history of science go to the closest discipline's misc topic (mostly `chemistry-misc`, `biology-misc` for dissection and microbe lab work). The topic list stays broad so students can practise similar ideas together; NSB's printed answers are not second-guessed.

## 2026-11-25: Topic tags, piloted on one set (QB-11, QB-12)

- Tags live in data files like transcriptions: `tags/topics.yaml` is the topic list, and `tags/<level>/<set>.yaml` gives every question in a set one or more topic IDs. Each topic belongs to one discipline, and a question's disciplines are worked out from its topics, so the two can't disagree.
- Disciplines are the six 2022 subjects. After John's review: every question printed as Energy is filed under energy and also under the science it asks about (a DOE-lab question about lichens is energy and biology). Each discipline has a `-misc` topic for questions that fit no topic well, such as the DOE question about supervised learning (`energy-misc`).
- John can't check every tag, so he reviewed the 10 least certain ones. Wrong tags found later will be reported through the website's report button (WEB-10), which gets a "wrong tag" option.
- Tagging is costly in usage, so it starts with one set: ms/set15 (2021, 300 questions, all text, no image-only questions), tagged by Claude in a session from the question text with no API. John reviews it before any other set is tagged.
- Tags fill fields that were already in the format (`tags.source` is "ai", `tags.reviewed` comes from the file), so `schema_version` stays 1.
- The roadmap says the sub-topic list (QB-11) waits until the subject pass is done. The pilot still drafts one because subjects are worked out from topics; John can edit or trim it.

## 2026-11-24: Short-term roadmap

- The roadmap has one short list, **Now**, and everything else is **Later** or **Parked** (Next and Nice to have are folded into Later). Only Now items are worked on.
- Short term: QB-12 (subject tags only, piloted on one set with John's review) and QB-34. The sub-topic list (QB-11) waits until the subject pass is done.
- QB-31 (AI vision API) and QB-19 are dropped, not deferred: nothing is flagged any more, and QB-19 was already covered.

## 2026-11-24: Fraction and root bars mean the text needs review (QB-35)

- John found Set 01 Round 1 bonus 14 on the site reading "convert rd to a decimal: 3"; the PDF prints 1 over 3 with "rd". The parser now flags any question or answer with a fraction or root bar, found as a short horizontal rule with printed characters just above and below it.
- Flagged questions show their image on the website until a transcription is reviewed. Questions already transcribed and reviewed stay verified.

## 2026-11-24: When an ACCEPT is split into several answers (QB-32)

- A printed ACCEPT is split only on a lower case "or" (the older sets use it between upper case answers, "D-GLUCOSE or DEXTROSE"), and only when the entry has no comma, no lower case "for" and doesn't start with a sign ("+ or -").
- Commas are split only when every part is a number with the same value ("6 18/25, 6.72"). Other commas and upper case OR are left alone, because they are usually part of one answer ("1, 2, AND 4", "Y OR ORDINATE AXIS").
- Printed "(Solution: ...)" working is dropped from `answer.text` and kept in `answer.raw`. Publishing it as its own field is QB-33.

## 2026-11-24: Transcriptions restore multiple choice (QB-10)

- When the parser can't read a multiple choice question's four choices or its answer letter, it makes the question short answer. In set 06 that happened to 17 of the 62 flagged questions.
- A transcription may now give the choices and `answer.choice` for such a question. That makes it `multiple_choice` again and adds a note saying so. The reverse (leaving out the choices of a question the parser read as multiple choice) still stops the parse.
- This changes no field in the question format, so schema_version stays 1.

## 2026-11-23: Transcriptions for unreadable math (QB-10)

- Text and LaTeX for questions the parser can't read go in `transcriptions/<level>/<set>.yaml`, one file per set, applied after `corrections.yaml`. They are data files a person can review and edit, like corrections, not parser code.
- An entry changes nothing the website shows until it is marked `reviewed: true`: until then the question stays flagged `needs_review` and the images are shown. Reviewed entries become `verified`.
- The first batch (set 01, 28 questions) was transcribed by Claude reading the question images directly in a session, so no API key or spending was needed. Running the rest through an API (QB-31) waits for John's OK on a key and cost.
- `python -m scibowl_qb.transcription_review` makes a self-contained review page with each image next to the rendered LaTeX.
- After John's first review: ACCEPT and DO NOT ACCEPT answers are transcribed with LaTeX too, and the parse fails if a printed one is missing. They go in new optional fields `answer.accept_latex` and `answer.do_not_accept_latex`. `schema_version` stays 1 because older readers can ignore optional fields; only changes that break readers bump it.

## 2026-11-23: Never show the answer in a question image or text (QB-28)

- Found while testing the website on v1.0.0: 148 question images reached into the ANSWER row, many showing all or part of the answer, which game mode must never do. The question image now always stops above the ANSWER row (including numerators printed above the word ANSWER).
- Text can't be fixed by position alone: some math fonts report text lower than it is drawn, so question math and answer pieces look the same. Questions with text in the ANSWER row are marked needs_review instead (75 of them), which makes the site show the clean image.

## 2026-11-23: Releases and content checks (QB-09, QB-06)

- The dataset is published as GitHub Releases on this repo, created by pushing a `vX.Y.Z` tag. Each release has `questions.json`, `images.zip` and `manifest.json`. Nothing is published from a pull request.
- The website pins a release version and downloads it at build time, so the site only changes when its pinned version is bumped.
- Content rule: every problem the checks find must be fixed or flagged `needs_review` (images are shown instead). Unflagged problems stop the release.
- Dataset versions: major for a question format change, minor for added or fixed questions, patch for small corrections.

## 2026-11-23: Layout failures (QB-08)

- A numbered line ends a question only if it looks like a question start (a known subject or a printed Short Answer / Multiple Choice). Numbered statements inside a question stay in the question.
- Page footers and separator rows are dropped while reading the PDF, so they never reach question or answer text, and they are left out of the images.
- Questions whose formulas overlap the text in the PDF (mostly set 06 and 07 math) are left flagged `needs_review` with images as the fallback. QB-10 (AI vision) is the fix for those, not more parser rules.

## 2026-11-23: Set 16 (QB-24)

- Set 16 is the nine 2022 middle school rounds John downloaded. From 2022 the middle school rounds use six subjects (Biology, Chemistry, Earth and Space, Energy, Math, Physics) and 18 toss-ups per round, so `biology`, `chemistry` and `physics` are middle school categories too, not only high school ones.

## 2026-11-23: Set 15 round 7 (QB-23)

- `ms/set15/Set-7-HS-2021.pdf` was the high school round. John supplied the middle school version, `Set-7-MS-2021.pdf`, and it replaced the high school file. Set 15 is now 300 questions (10 rounds of 30).

## 2026-11-23: Subjects and question style (QB-07)

- Earth Science and every Earth and Space variant map to `earth_and_space`. The printed label stays in `category_raw`.
- The few high school labels (Biology, Chemistry, Physics) map to their own high school categories rather than being forced into middle school ones.
- A question that prints all four choices W) to Z) is multiple choice, even if its label says Short Answer. The printed label used to be ignored when it followed a dash ("Earth & Space – Multiple Choice"), and the style was guessed; now it is read.
- A question with no printed subject keeps its words as question text, and gets its subject from `corrections.yaml`.

## 2026-11-23: Question format v1 (QB-01)

- One JSON file holds a list of questions under `schema_version: 1`; see `docs/question-format.md`.
- Question IDs are derived from level, set, round, number and part, so they stay stable across re-parses.
- Every text field has a plain `text` and an optional `latex`; images are always kept as the fallback.
- Answers keep the printed `raw` text and split out `accept`, `do_not_accept` and `pronunciation`.
- `quality.text_status` (images_only, auto, verified) tells the website when it can trust the text.

## 2026-11-23: Initial plan

- Two repos: `scibowl-question-bank` (this one) and `scibowl-prep-lab` (website). The old `nsb` repo is kept as is, for reference.
- Middle school only for now; high school later.
- DOE question text may be shown publicly on the website.
- First rebuild and improve the pdfplumber parser on a new structure. Only after that, use an AI vision model to produce text with LaTeX, one or two sets at a time with review.
- Topic tagging will be AI-based; the topic list is generated later.
- Images stay as the fallback whenever text isn't verified.
