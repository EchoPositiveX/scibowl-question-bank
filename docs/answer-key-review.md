# Answer keys to review

Questions whose printed answer, or the question itself, looks wrong. We keep every question exactly as the source PDF prints it; this list is only for John to review and check against other sources. Nothing here changes the released data.

**Running total: 7** (6 answers, 1 wording)

## How to add one

Whenever any work in this repo (parsing, transcription, links, tagging) turns up a question whose key looks wrong:

1. Add a row to the table below, with the next number, and update the running total above.
2. Give the question ID, where it is in the packet, the printed answer, what looks right and why, and where it was found (PR or issue).
3. Mention it in the PR description too.

Don't change the question or its answer. Misprinted answer letters, where the printed text names a different choice than its letter, are a different case: they are fixed in `corrections.yaml` (see the 2026-11-29 decision in `docs/decisions.md`) and don't go here.

If John decides a key should change, the fix goes in `corrections.yaml` with a reason, per `docs/fixing-questions.md`, and the row's Status changes to say so.

## List

| # | Question ID | Where | Question (short) | Printed answer | What looks right | Found in | Status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | `ms-set13-de1-for-web-q18-tossup` | Set 13, DE1, toss-up 18 | Boys to girls is 2:3 out of 1,500 students. How many are girls? | 1000 | 900. Girls are 3/5 of 1,500. | #47 | Open |
| 2 | `ms-set13-rr5-for-web-q07-bonus` | Set 13, RR5, bonus 7 | The boundary between the troposphere and the mesosphere? | TROPOPAUSE | The tropopause is between the troposphere and the stratosphere. The answer fits if the question meant stratosphere. | #47 | Open |
| 3 | `ms-set13-rr5-for-web-q11-tossup` | Set 13, RR5, toss-up 11 | The brightest star in the northern hemisphere of the sky? | SIRIUS | Sirius is in the southern half of the sky (declination about -17°). It is the brightest star seen from northern latitudes; the brightest star in the northern sky is Arcturus. | #47 | Open |
| 4 | `ms-set13-rr5-for-web-q24-tossup` | Set 13, RR5, toss-up 24 | The only blood vessel that carries oxygen-rich blood away from the heart? | PULMONARY VEIN | The pulmonary veins carry oxygen-rich blood to the heart. The answer fits if the question meant toward. | #47 | Open |
| 5 | `ms-set14-2020-ms-rd16-q11-bonus` | Set 14, Round 16, bonus 11 | The smallest 5-digit number with 5 different digits that is divisible by 9? | 10,278 | 10,269. Its digits 1, 0, 2, 6, 9 are all different and add to 18. | #48 | Open |
| 6 | `ms-set14-2020-ms-rd14-q21-tossup` | Set 14, Round 14, toss-up 21 | Thigmotropism... "This form of taxis" responds to which stimulus? | Y) TOUCH | The answer is right, but thigmotropism is a tropism, not a taxis. Wording only. | #48 | Open |
| 7 | `ms-set16-2022-ms-8-q16-bonus` | Set 16, 2022-MS-8, bonus 16 | Which of solar flares, coronal mass ejections and the aurora borealis are caused by magnetic reconnection? | 1, 2 | Possibly all three. Reconnection in Earth's magnetotail is widely described as what triggers auroral substorms. | #51 | Open |
