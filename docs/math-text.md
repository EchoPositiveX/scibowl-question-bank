# Printed math in question text (QB-52)

John's rule: a question's text must read exactly as the PDF prints it, with no added analysis.
Where the text can't show the math yet, the question is flagged `needs_review` so the website
shows the PDF image instead. Nothing is shown as text while it is known to be wrong.

## How each batch works

1. Fix one kind of math in the parser, for all 16 sets at once.
2. `python -m scibowl_qb.text_diff old/questions.json new/questions.json --scan scan.csv` lists every
   question whose text changed. Any change that isn't the kind being fixed is a bug, fixed before review.
3. `python -m scibowl_qb.diff_review` builds the data for the review page: each changed question's
   PDF image beside its old and new text. John marks each one as matching the PDF or not.
4. Approved questions go in `tests/golden/math_text.yaml` (`tests/test_math_text.py`). Questions he
   marks wrong for another kind of math are flagged and listed below until their batch.
5. A pull request, then a release.

## Making sure nothing is missed

`python -m scibowl_qb.math_scan` reads every PDF, not the parsed text, and lists every place
flat text can lose math: small raised or lowered characters, √ signs, arrows, symbol-font codes
("(cid:NNNN)", "!", private-use characters), math drawn as lines (roots), and pictures pasted into
the text. The parser uses the same marks: a question is flagged when the text is missing a printed
superscript, or has drawn math, a picture or a symbol code (`Printed math missing from the text`
in its notes). The work is done when no question carries that note.

## Batches

| Batch | Kind | Status |
|---|---|---|
| 1 | Exponents and ion charges, written as Unicode superscripts (2³, 10⁻⁴, PO₄³⁻'s ³⁻) | Reviewed by John 2026-12-02: 334 of 370 match; the rest are below |
| 2 | Math subscripts (log₃ 10, x₁) | Reviewed with batch 3 by John 2026-12-02: 235 of 259 match after one round of fixes; the rest are below |
| 3 | Chemistry subscripts (H₂O, SO₄(aq)), reviewed together with batch 2 so both read the same way | Same review as batch 2 |
| 4 | Square roots, including roots drawn as lines (√, ∛, and √(…) when the root covers more than one term) | Reviewed by John 2026-12-02: 84 match; the rest are below |
| End | Questions too hard for their batch, fixed one by one by hand, including Set 5's blank boxes | Reviewed by John 2026-12-03: all 50 typed or checked by hand; 3 stay flagged because the PDF itself is blank |
| 5 | Reaction arrows (Wingdings "à") and symbol codes | Reviewed by John 2026-12-02: 30 of 31 match; the rest are below |
| 6 | Fractions, pictures pasted into the text and other leftovers | Reviewed by John 2026-12-03: 109 of 112 match; his 3 notes were fixed and the 5 questions that changed approved from site screenshots |
| 7 | Reviewed transcriptions that write powers as x^2 | Reviewed by John 2026-12-03: all 65 match |
| Scan | Final `math_scan` of every PDF | 2026-12-03: two Set 5 degree signs fixed; nothing else missed |

Superscripts use the Unicode characters that exist (digits, + − = ( ), and most lowercase
letters). A raised run with no Unicode form, such as 5 raised to n/k (Set 8 Round 9 toss-up 21),
leaves the question flagged. Ordinals after a number ("5th") stay plain text; after a letter
("the nᵗʰ term") they are superscripts like any other.

Subscripts work the same way, with the characters that exist (digits, + − = ( ) and some
lowercase letters). A state symbol after them stays plain, as chemistry writes it: SO₄(aq),
H₂O(l). A lowered capital, such as P_T in Dalton's law or NOₓ printed with a capital X, has no
Unicode form, so its question stays flagged. Two small numbers stacked one over the other are a
fraction, not a subscript, and are left for batch 6.

## Marked wrong in batch 1, waiting for a later batch

Each of these shows its PDF image on the site (flagged) or its reviewed transcription (verified)
until its batch fixes it.

| Question | Shown as | Batch | John's note |
|---|---|---|---|
| `ms-set01-m-round13-q02-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | This one is still wrong.  There is an issue with the fractions across multiple lines |
| `ms-set01-m-round13-q12-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | This one is still wrong.  There is an issue with the fractions across multiple lines |
| `ms-set01-m-round13-q23-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | This one is still wrong.  There is an issue with the fractions across multiple lines |
| `ms-set01-m-round14-q21-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | This fixes teh exponenet issue, but the rest has other problems |
| `ms-set02-sample-questions-r6-q23-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | The exponenet is better, but it should be 4/3 pi r squared |
| `ms-set02-sample-questions-r9-q23-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | The exponenet is fixed, but there is an issue with the fractions |
| `ms-set03-round-10c-ms-q13-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | Exponenet in the answer is fixed, but still issues with it. Also the question could be wrong. That also has exponents but wasn't flagged |
| `ms-set03-round-11c-ms-q12-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | The answer is fixed, but I would guess the question and choices would need to be fixed as well |
| `ms-set03-round-11c-ms-q17-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | The answer is fixed, but I would guess the question and choices would need to be fixed as well |
| `ms-set04-round11-q04-bonus` | flagged | end (by hand) | The answer was updated, but the question also has exponents and wasn't updated |
| `ms-set04-round13-q08-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | The answer was updated, but the question also has exponents and wasn't updated. The answer is also 1/y, not sure if that is parsing correctly |
| `ms-set04-round13-q11-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | The answer was updated, but the choices also has exponents and wasn't updated |
| `ms-set04-round14-q14-tossup` | flagged | 4 square roots | It gets the exponenet, but mess with the fourth root |
| `ms-set04-round14-q25-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | There are exponenets in the choices that aren't caught |
| `ms-set05-round1-q21-bonus` | flagged | end (Set 5 boxes) | same box issue in teh PDF |
| `ms-set05-round1-q21-tossup` | flagged | 4 square roots | It gets the exponent. There is a box under the square root that is likely wrong, and square root is missed |
| `ms-set05-round13-q20-bonus` | flagged | end (Set 5 boxes) | This has boxes as well |
| `ms-set05-round16-q06-tossup` | flagged | end (Set 5 boxes) | This has boxes in the question |
| `ms-set05-round2-q25-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | The question has exponenets taht arent'changed |
| `ms-set05-round8-q20-bonus` | flagged | 4 square roots | Exponent is fixed, still an issue with the square root around it |
| `ms-set05-round9-q10-bonus` | flagged | end (Set 5 boxes) | This has a box in the PDF |
| `ms-set05-round9-q16-tossup` | flagged | end (Set 5 boxes) | This has a box in the PDF |
| `ms-set06-round16-q20-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | The exponenets are fixed but there is an issue with fractions in the answer |
| `ms-set06-round3-q25-bonus` | text | done (batch 6) | This gets the exponents but there is a fraction that is messed up |
| `ms-set06-round5-q04-bonus` | text | done (batch 6) | This question is messed up in many ways |
| `ms-set06-round5-q16-tossup` | text | done (batch 6) | This question is messed up in many ways |
| `ms-set07-ms-round-11-q07-tossup` | text | done (batch 6) | This has farction issues |
| `ms-set07-ms-round-4-q16-bonus` | flagged | end (by hand) | This has a lot of issues |
| `ms-set08-round-10-a-q01-bonus` | flagged | 4 square roots | sq root |
| `ms-set08-round-14-a-q10-tossup` | text | done (batch 5) | (no note) |
| `ms-set08-round-3-a-q21-bonus` | text | done (batch 5) | The answer wasn't updated |
| `ms-set08-round-9-a-q15-bonus` | text | done (batch 5) | Lots of issues with this one |
| `ms-set08-round-9-a-q21-tossup` | flagged | end (by hand) | why does this need review as the flag? |

## Marked wrong in batches 2 and 3, waiting for a later batch

The subscripts in these are right, but something else in them isn't yet. Each shows its PDF
image on the site (flagged) or its reviewed transcription (verified) until its batch fixes it.
Four had no flag and are flagged in `corrections.yaml` until then. The stacked fractions (Sets 6
and 7) are for a separate fractions pass, as John asked on 2026-12-02.

| Question | Shown as | Batch | John's note |
|---|---|---|---|
| `ms-set01-m-round09-q19-bonus` | flagged | 5 arrows and symbol codes | This has a box instead of an arrow. The subscripts look good |
| `ms-set01-m-round15-q20-tossup` | flagged | 5 arrows and symbol codes | This has a box instead of an arrow. The subscripts look good |
| `ms-set01-m-round18-q15-bonus` | flagged | 5 arrows and symbol codes | This has a box instead of an arrow. The subscripts look good |
| `ms-set02-sample-questions-r8-q01-tossup` | flagged | 5 arrows and symbol codes | Less than or equal to is wrong. The fix does improve, but only partially |
| `ms-set03-round-13c-ms-q03-bonus` | flagged | 5 arrows and symbol codes | Fixes the subscript but not the arrow |
| `ms-set03-round-13c-ms-q15-bonus` | flagged | end (by hand) | Fixes subscript, but still issues with the rest |
| `ms-set03-round-15c-ms-q01-tossup` | flagged | 5 arrows and symbol codes | Fixes the subscript but not the arrow |
| `ms-set05-round1-q21-tossup` | flagged | end (Set 5 boxes) | Fixes one issue, still has the box problem |
| `ms-set05-round8-q20-bonus` | flagged | 4 square roots | Still has a square root issue |
| `ms-set06-round10-q03-bonus` | flagged | 5 arrows and symbol codes | Fixes some but not the arrow |
| `ms-set06-round12-q12-tossup` | text | done (batch 6) | fixes the minus, but teh function fraction is not shown correctly |
| `ms-set06-round14-q05-bonus` | flagged | 5 arrows and symbol codes | subscripts are fixed, issues with arrows (one added, one dropped) |
| `ms-set06-round16-q06-tossup` | text | done (batch 6) | Wrong, should just be a fraction |
| `ms-set06-round16-q12-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | Wrong, should just be a fraction |
| `ms-set06-round2-q04-bonus` | text | done (batch 6) | This should be a fraction, 1/4, not a sub / superscript issue |
| `ms-set06-round2-q10-tossup` | text | done (batch 6) | This should be a fraction, 1/6, not a sub / superscript issue |
| `ms-set06-round7-q02-tossup` | flagged | end (by hand) | I don't see the answer updated or some of the choices |
| `ms-set06-round8-q21-bonus` | flagged | end (by hand): the arrow is drawn with lines | Fixed the subscript, has an arrow issue |
| `ms-set06-round9-q04-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | This is not correct at all. Needs different parsing |
| `ms-set07-ms-round-11-q19-bonus` | text | done (batch 6) | These are parsing the fractions wrong |
| `ms-set07-ms-round-14-q15-tossup` | text | done (batch 6) | These are parsing the fraction wrong |
| `ms-set07-ms-round-7-q09-tossup` | flagged | 5 arrows and symbol codes | Fixes sub script, still has an arrow issue |
| `ms-set07-ms-round-8-q09-bonus` | flagged | end (by hand) | The answer is totally wrong, the parenthesis are meesed up |
| `ms-set08-round-10-a-q01-tossup` | flagged | 5 arrows and symbol codes | This has theta issues, but the subscripts are good |

## Marked wrong in batch 4, waiting for a later batch or the end

Roots drawn with lines (Sets 1 to 5) now read as √, ∛ or √(…). The questions below still don't
match their PDF for another reason. Transcribed ones show their checked text on the site; the
rest are flagged, so the site shows the printed image. "End" means fixed by hand at the end
(John, 2026-12-02).

| Question | Shown as | Batch | John's note |
|---|---|---|---|
| `ms-set01-m-round13-q23-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | (no note) |
| `ms-set01-m-round14-q11-bonus` | flagged | end (by hand) | Square root is right but it is missing the superscript on the x |
| `ms-set01-m-round14-q21-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | (no note) |
| `ms-set01-m-round16-q09-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | I want to verify the choices too |
| `ms-set03-round-10c-ms-q13-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | Is the question right? the answer is |
| `ms-set03-round-11c-ms-q07-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | Is the question right? the answer is |
| `ms-set03-round-12c-ms-q21-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | Is the question right? the answer is |
| `ms-set03-round-12c-ms-q21-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | Is the question right? the answer is |
| `ms-set03-round-13c-ms-q15-bonus` | flagged | end (by hand) | I need to see how the answer will look on the web page, this one is messy |
| `ms-set03-round-13c-ms-q25-tossup` | flagged | end (by hand) | (no note) |
| `ms-set03-round-14c-ms-q09-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | Is the question right? the answer is |
| `ms-set03-round-4c-ms-q11-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | (no note) |
| `ms-set03-round-7c-ms-q23-bonus` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | Is the question right? the answer is |
| `ms-set04-round16-q15-tossup` | flagged | 5 arrows and symbol codes | What about choice y? |
| `ms-set04-round5-q20-tossup` | verified (transcribed) | done (batch 7; the site shows the reviewed transcription) | Is the question right? the answer is |
| `ms-set05-round1-q21-tossup` | flagged | end (Set 5 boxes) | Better, sill has the cid issue |
| `ms-set05-round16-q06-tossup` | flagged | end (Set 5 boxes) | still has the boxes |
| `ms-set05-round9-q16-tossup` | flagged | end (Set 5 boxes) | still has teh box |
| `ms-set06-round1-q16-bonus` | flagged | end (by hand) | The qusetion and the answer are mixed |
| `ms-set06-round14-q22-tossup` | flagged | end (by hand) | how do these look on the website |
| `ms-set06-round15-q11-tossup` | flagged | end (by hand) | (no note) |
| `ms-set06-round3-q19-bonus` | flagged | end (by hand) | (no note) |
| `ms-set06-round8-q12-bonus` | flagged | end (by hand) | What needs review? |
| `ms-set07-ms-round-10-q05-tossup` | flagged | end (by hand) | (no note) |
| `ms-set07-ms-round-11-q01-bonus` | flagged | end (by hand) | Why is it needs review |
| `ms-set07-ms-round-11-q01-tossup` | flagged | end (by hand) | (no note) |
| `ms-set07-ms-round-11-q13-tossup` | flagged | end (by hand) | (no note) |
| `ms-set07-ms-round-14-q03-bonus` | flagged | end (by hand) | mixing answer and question |
| `ms-set07-ms-round-15-q05-bonus` | flagged | end (by hand) | what changed? |
| `ms-set07-ms-round-15-q08-bonus` | flagged | end (by hand) | What changed? |
| `ms-set08-round-15-a-q12-tossup` | flagged | 5 arrows and symbol codes | (no note) |
| `ms-set08-round-4-a-q21-bonus` | flagged | 5 arrows and symbol codes | (no note) |
| `ms-set08-round-9-a-q15-bonus` | flagged | 5 arrows and symbol codes | (no note) |
| `ms-set09-regionalms-9a-q06-tossup` | flagged | end (by hand) | (no note) |

### Set 5's blank boxes

Set 5 prints some minus signs in a Symbol font that shows as an empty box, even in the PDF
(the text reads "(cid:0)"). The "read as" notes say they are minus signs, but John chose to leave
them for the end (2026-12-02). These 10 questions were flagged until the end list (now fixed):
`ms-set05-round1-q21-bonus`, `ms-set05-round1-q21-tossup`, `ms-set05-round11-q21-bonus`, `ms-set05-round12-q22-tossup`, `ms-set05-round13-q20-bonus`, `ms-set05-round14-q16-bonus`, `ms-set05-round16-q06-tossup`, `ms-set05-round3-q18-bonus`, `ms-set05-round9-q10-bonus`, `ms-set05-round9-q16-tossup`.

## Batch 5: arrows and symbol codes

Symbol-font codes now read as the characters the PDF shows: Wingdings arrows (Sets 1 and 3),
Set 3's Symbol-font minus, times and absolute-value bars, Set 4's Cambria Math root, Adobe Symbol
codes (θ, °, √, minus in Set 8) and Set 8's Cambria Math "(cid:N)" codes. Cambria Math arrows
that pdfplumber placed on the next line are put back on theirs (Sets 6 and 7), an underlined "<"
reads as "≤" (Set 2), and a root printed as a character takes its index (∜) and parentheses
under its bar. John approved 30 of the 31 questions whose site view changed (2026-12-02). The
4 he marked "solution isn't shown" match how the site handles every printed solution: it is
kept in `answer.raw`, and showing it is website item WEB-114.

| Question | Shown as | Batch | John's note |
|---|---|---|---|
| `ms-set08-round-11-a-q07-bonus` | flagged | waiting for John | Can't tell on this one, too confusing with the red and green |

Still flagged after batch 5: Set 5's blank boxes, Set 6 Round 8 bonus 21 (an arrow drawn with
lines) and the stacked fractions and pictures for batch 6.

## Batch 6: fractions and equation-editor numbers

A fraction printed as a numerator over a bar over a denominator now reads as "a/b", with
parentheses around a part of more than one term: (x + 2)/(x√2). Equation-editor (Cambria Math)
characters in Sets 5 to 7, which pdfplumber reports about one and a half lines too low, are put
back on their line; before this, about 90 questions in Sets 6 and 7 showed text with numbers
missing ("the points and?"). John approved 109 of the 112 questions whose site view changed
(2026-12-03). His three notes asked for clearer text, now the rule everywhere:

- A fraction in front of a letter gets parentheses: y = (3/4)x + 2, not 3/4 x.
- A root over more than one number or letter gets parentheses: √(72𝑎⁴𝑏³), 6𝑎²𝑏√(2𝑏). One number
  or one letter with its exponent stays bare: √27, √x².
- A mixed number's fraction is one small fraction: 6⅔%, 5½%, or ⁵⁄₁₂ where Unicode has no single
  character. John checked these on screenshots of the site before approving them.

Fractions whose parts include a symbol code, pasted pictures (Set 4), matrices and drawn
arrows stay flagged and are on the end list.

## Batch 7: transcribed powers

The plain `text` of reviewed transcriptions writes powers and subscripts as Unicode, like
the parser: x², 10⁻⁴, sin⁻¹, log₅, Cₚ. LaTeX is unchanged; the website typesets these questions
from it. A power with no Unicode form stays as written: x^(1/2), (k)^(−1/3), a^1.5. John
approved all 65 changed questions (2026-12-03); for two in Set 5 whose PDF prints a blank box,
the printed answer shows the box is a minus sign.

## End list: fixed by hand

The 53 questions still flagged after batch 7 were typed or checked by hand from the PDF images,
as `corrections.yaml` entries marked verified, and reviewed by John in two parts (2026-12-03).
50 now show text instead of the printed image:

- Set 4's pasted pictures and Set 8's symbol-code fractions are typed as the PDF prints them.
- Set 5's blank boxes are minus signs: the "read as" notes or the printed answers say so for every
  one but `ms-set05-round12-q22-tossup`, where John chose minus signs for the last two.
- Powers with no Unicode form are written x^(3/2); a subscript with no Unicode letter is written
  P_T in the plain text. The site typesets the questions that need it from LaTeX: the matrix in
  `ms-set06-round7-q01-bonus` and Dalton's law in `ms-set06-round7-q02-tossup` (upright letters,
  as printed), checked by John on screenshots of the site.
- Questions that were only flagged for an image the text already matched are unflagged.

Three questions stay flagged, so the site keeps showing the printed image, because the PDF
itself prints a blank picture where the math belongs: `ms-set04-round6-q18-tossup`,
`ms-set04-round12-q10-bonus` and `ms-set04-round12-q13-bonus`.

## Final scan (2026-12-03)

`math_scan` against the v1.13.0 release found 2,016 marks in 672 questions. Every mark is either
shown in the text, in a hand-checked transcription, or in one of the three blank-PDF questions
above, with one exception: two Set 5 questions printed a degree sign as a raised "o" followed by
a raised space ("31o Celsius"), which the degree rule didn't expect. The parser now allows the
space, so `ms-set05-round10-q12-bonus` reads 31° Celsius, 74° and 84° Fahrenheit and
`ms-set05-round11-q24-bonus` reads 45°. A full parse changes no other question.

Ordinals after a number (4th, 21st) stay plain text, as decided above. The 29 transcribed
questions still carry the scan's `Printed math missing from the text` note, but their checked
transcription replaces the parsed text, so only the three blank-PDF questions are flagged and
QB-52 is done.
