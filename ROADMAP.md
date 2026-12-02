# Roadmap: Science Bowl Question Bank

How this file works:

- Every item has an ID (`QB-NN`) and one line. Add detail in the pull request, not here.
- **Now** is the short-term list: the only items being worked on, one or two at a time. When an item's pull request merges, move it to **Done** with the PR number.
- New ideas go in **Later** or **Parked**. Anyone (person or AI) can add them.
- IDs are never reused, so they stay safe to reference.

## Now

- QB-44 Chosen links for the other middle school sets, one set at a time, each reviewed by John and released before the next (order: 12 to 16, then 10 down to 1); Sets 10 and 12 to 16 released (v1.3.0 to v1.6.0); Sets 9 to 1 in review

## Later

- QB-16 Difficulty from the round: each round gets a stage from its place in its set (round robin, early elimination, championship), scaled by the set's own number of rounds (or read from round names) so sets with 10 and 17 rounds line up; later refined from real usage
- QB-39 Split the 11 topics with 300+ questions into subtopics (about 4,200 questions re-tagged) and merge a few tiny ones (trigonometry into plane geometry, animal behavior into ecology, logic and sets into math misc, re-tag the 9 physics misc questions); analysis: https://claude.ai/artifact/GXL9Ej9qcKK8kML6uYUGU8
- QB-40 Study guide per topic, written by AI from that topic's questions (key ideas, most-asked answers, common mix-ups, worked methods for math), a pilot of two topics first, each batch reviewed by John
- QB-41 Flashcard export per topic: a CSV of question and answer that imports into Anki or Quizlet, for studying away from the site

- QB-45 Fix garbled math in 17 questions (10 in Set 5, 7 in Set 8) where PDF extraction left "(cid:NNNN)" codes in place of symbols, for example Set 8 Round 6 bonus 2 and Round 9 bonus 15; restore the text with corrections or a font mapping fix
- QB-46 Math questions whose equation text landed in the answer field (at least 21, mostly in sets 6 and 7, e.g. Set 7 Round 14 bonus 21 reads "x y and xy" with answer "16 – = 4 = 60,"; the PDF says x – y = 4 and xy = 60, answer 16); flag them needs_review so the site shows the image, then fix the parser or transcribe
- QB-47 Square root signs lost in PDF extraction (at least 8 questions in Set 5, e.g. Round 5 bonus 12's answer reads "41" where the PDF means √41, and Round 8 bonus 1's reads "9 5" for 9√5); flag them needs_review so the site shows the image, then transcribe
- QB-48 Garbled math in 16 Set 4 questions that are not flagged needs_review: lost roots, exponents, fractions and π (e.g. Round 13 toss-up 15's answer reads "5 , -5" for ±5√2), and three expressions that are images in the PDF (Round 2 toss-up 16, Round 8 bonus 11, Round 13 toss-up 18); flag them needs_review so the site shows the image, then transcribe
- QB-49 Lost exponents, roots, subscripts and reaction arrows in 29 Set 3 questions that are not flagged needs_review (e.g. Round 3 bonus 17 reads "3.14 and 93" for 3.14 × 9³, Round 9 toss-up 24 reads "log 2(x + 1)" for log 2^(x+1), and three equations show "à" for →); flag them needs_review so the site shows the image, or fix the parser's superscript handling for this set
- QB-50 Lost exponents and roots in 12 Set 2 questions that are not flagged needs_review (e.g. Round 1 bonus 4 reads "105 divided by 103" for 10⁵ ÷ 10³, Round 3 bonus 25 reads "2 25" for 2√25, and Round 8 bonus 21's answer reads "5 3" for 5√3); flag them needs_review so the site shows the image, or fix the parser's superscript handling for this set
- QB-51 Lost exponents, roots and reaction arrows in 35 Set 1 questions that are not flagged needs_review (e.g. Round 9 toss-up 1 reads "23 × 32" for 2³ × 3², Round 14 toss-up 16 reads "792" for 79², and Round 13 toss-up 7 reads "3 3" for 3√3); flag them needs_review so the site shows the image, or fix the parser's superscript handling for this set
- QB-43 Monthly link check: a scheduled GitHub Action reopens every chosen link, updates redirected ones to their final address and flags broken ones for replacement in the next release

## Parked

- QB-13 High school question sets
- QB-30 Smaller images: 150–200 dpi or palette PNGs would cut images.zip (331 MB) to well under half; the site already copies only the images it shows and caches them, so this waits until hosting needs it

## Done

- QB-42 Chosen article links: `links/` format, validator and the optional `links` field; all 782 Set 11 questions have Start here, Go deeper and Wikipedia links (90 have only Wikipedia because no approved page teaches them), every link opened and checked
- QB-12 AI topic tags on every question: all 16 middle school sets tagged with one or more of 66 topics, which give each question its 2022 subjects (#32 to #40), published in v1.1.0 and used by the website's Review by Topic (WEB-07)
- QB-11 Topic list drafted with AI and edited by John: `tags/topics.yaml`, six subjects and 66 topics, done as part of QB-12
- QB-17 Dropped (roadmap review 2026-11-30): near-duplicate detection isn't needed now
- QB-18 Dropped: the packets' own pronunciation notes are already published; AI-written hints aren't worth the effort
- QB-20 Dropped: the 50-question golden set (QB-05) is the test set, and the website loads real releases
- QB-03 Dropped: a full text parse is under a minute with `--jobs`, so caching isn't needed
- QB-14 Dropped: the transcription review page (QB-10, QB-34) did this job, no question is flagged, and problems now come in through the website's Report button
- QB-33 Dropped: the printed (Solution: ...) working (177 answers) stays only in answer.raw; it lost its exponents in the PDF text, so each would need a reviewed transcription
- QB-15 Dropped: printed ACCEPT answers are already published, and self-check has the student mark themselves
- QB-38 Fixed six answer letters misprinted in the source packets (the answer's text is one choice, its letter another, e.g. set 01 Round 18 toss-up 7 "X) LAVA DOMES" is W); new `answer_choice_mismatch` content check stops a release if it happens again
- QB-34 Review pages now carry KaTeX 0.16.47 (the website's version) with its script, styles and woff2 fonts inside the HTML, so math renders the same offline and in any viewer
- QB-25 Found the missing questions in sets 02–04: four had misprinted labels (no ")" after the number, "TOSS- UP" with a space) and now parse; the other two are set 3 Round 7C question 8, which the source omits
- QB-31 Dropped: after QB-37 no question is flagged needs_review, so there is nothing left for an AI vision API to transcribe
- QB-19 Dropped: covered by `quality.notes` in QB-01
- QB-37 Filled in set 04 Round 4 toss-up 21 (OTEC), whose choices X and Y and answer digit are blank images in the PDF: X) 10, Y) 20, answer Y) 20, via corrections.yaml
- QB-36 Transcribed and John reviewed the 65 questions QB-35 flagged (sets 01, 02, 03, 04, 05, 08 and 13) (#26, #27, #28, #29). Set 13 RR2 toss-up 13's answer is corrected to X) x^10. Published in v1.0.5
- QB-10 Transcribed text and LaTeX for every question the parser flagged needs_review (sets 01 to 09, 11 and 13), from the question images at no API cost, each set reviewed by John before merging (#15 to #17, #21 to #24). Published in v1.0.3; set 04 Round 4 toss-up 21 stayed flagged because its choices are missing from the PDF (filled in by QB-37)
- QB-35 Questions with a fraction or root bar (a short rule with characters just above and below) are flagged needs_review, so the website shows their image: their PDF text comes apart ("convert 1/3 to a decimal" read as "convert rd to a decimal: 3"). 65 more questions flagged; the 61 already transcribed stay verified
- QB-32 Parser fixes from the golden tests: chemical subscripts stay in place (C6H12O6, NH3), a superscript o after a number becomes °, no space before a final ?, printed (Solution: ...) working is dropped from the answer (kept in answer.raw), and ACCEPT lists split on a lower case "or" or on commas between equal numbers. A full parse changes about 700 fields against v1.0.2 and no question's flags
- QB-05 Golden tests: 50 questions from all 16 middle school sets, hand-checked against their images, in `tests/golden/questions.yaml`; `tests/test_golden.py` compares each field. 7 showed parser bugs, fixed in QB-32
- QB-29 Each PDF page is rendered once and all its images are cropped from it: image extraction is about 3x faster, with the same image files (palette PNGs, same size on disk)
- QB-28 Question images stop above the ANSWER row (148 crops in v1.0.0 reached into it, many showing the answer), and 75 questions whose text reaches into that row are marked needs_review so the site shows the image instead
- QB-27 Release workflow can publish from the Run workflow button (version input, main only), so a release no longer needs a tag push
- QB-26 GitHub Actions updated to their Node 24 versions (no more deprecation warning on runs)
- QB-09 Releases: `python -m scibowl_qb.release` builds questions.json, images.zip and manifest.json; pushing a `vX.Y.Z` tag publishes them as a GitHub Release after tests, validation, count and content checks pass; a "Run workflow" trial builds one set with a preview page and publishes nothing
- QB-06 Content checks (`python -m scibowl_qb.checks`): every problem must be fixed or flagged needs_review, or the release stops; found and fixed the 2022 moderator closing script leaking into the last answer
- QB-22 `--jobs N` parses PDFs in parallel (text-only full run under a minute on 4 cores)
- QB-08 needs_review down from 259 to 78: numbered statements ("1) … 2) …") no longer cut a question off before its answer, ANSWER spelling variants are read, blank choice lines (formulas) are kept, and page footers and separator rows are dropped; the old `Bad Questions.txt` cases are fixed
- QB-24 Added set 16 (nine 2022 middle school rounds, 324 questions), supplied by John
- QB-23 Set 15 round 7: replaced the high school PDF that was in the middle school set with the middle school round John supplied (set 15 is now 300 questions)
- QB-07 Every question has a category; "Earth & Space" and split or garbled subject lines fixed; printed Short Answer / Multiple Choice labels after a dash are now read (828 questions became multiple choice with their choices); wrapped choice lines stay with their choice
- QB-21 "Question problem" issue form, docs/fixing-questions.md, and tests/test_reported_issues.py for regression cases
- QB-04 `corrections.yaml`: the 7 overrides moved there with reasons, plus per-question fixes by ID; the parser fails on a correction that matches nothing
- QB-02 (#3) Parser ported: `python -m scibowl_qb.parse` (one set, one round, or all), same 11,374 questions as the old parser, full text-only run in about 2 minutes
- QB-01 (#2) Question format v1: JSON Schema, `python -m scibowl_qb.validate`, docs/question-format.md, 10-question sample file
- QB-00 Repo setup: roadmap, AI instructions, decisions log, Python skeleton, middle school PDFs (#1)
