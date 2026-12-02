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
| 4 | Square roots, including roots drawn as lines | Next |
| 5 | Reaction arrows (Wingdings "à") and symbol codes | |
| 6 | Fractions, pictures pasted into the text and other leftovers | |
| 7 | Reviewed transcriptions that write powers as x^2 | |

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
| `ms-set01-m-round13-q02-tossup` | verified (transcribed) | 7 transcriptions | This one is still wrong.  There is an issue with the fractions across multiple lines |
| `ms-set01-m-round13-q12-bonus` | verified (transcribed) | 7 transcriptions | This one is still wrong.  There is an issue with the fractions across multiple lines |
| `ms-set01-m-round13-q23-bonus` | verified (transcribed) | 7 transcriptions | This one is still wrong.  There is an issue with the fractions across multiple lines |
| `ms-set01-m-round14-q21-bonus` | verified (transcribed) | 7 transcriptions | This fixes teh exponenet issue, but the rest has other problems |
| `ms-set02-sample-questions-r6-q23-tossup` | verified (transcribed) | 7 transcriptions | The exponenet is better, but it should be 4/3 pi r squared |
| `ms-set02-sample-questions-r9-q23-bonus` | verified (transcribed) | 7 transcriptions | The exponenet is fixed, but there is an issue with the fractions |
| `ms-set03-round-10c-ms-q13-bonus` | verified (transcribed) | 7 transcriptions | Exponenet in the answer is fixed, but still issues with it. Also the question could be wrong. That also has exponents but wasn't flagged |
| `ms-set03-round-11c-ms-q12-tossup` | verified (transcribed) | 7 transcriptions | The answer is fixed, but I would guess the question and choices would need to be fixed as well |
| `ms-set03-round-11c-ms-q17-tossup` | verified (transcribed) | 7 transcriptions | The answer is fixed, but I would guess the question and choices would need to be fixed as well |
| `ms-set04-round11-q04-bonus` | flagged | 6 fractions, pictures and leftovers | The answer was updated, but the question also has exponents and wasn't updated |
| `ms-set04-round13-q08-tossup` | verified (transcribed) | 7 transcriptions | The answer was updated, but the question also has exponents and wasn't updated. The answer is also 1/y, not sure if that is parsing correctly |
| `ms-set04-round13-q11-tossup` | verified (transcribed) | 7 transcriptions | The answer was updated, but the choices also has exponents and wasn't updated |
| `ms-set04-round14-q14-tossup` | flagged | 4 square roots | It gets the exponenet, but mess with the fourth root |
| `ms-set04-round14-q25-tossup` | verified (transcribed) | 7 transcriptions | There are exponenets in the choices that aren't caught |
| `ms-set05-round1-q21-bonus` | flagged | 5 arrows and symbol codes | same box issue in teh PDF |
| `ms-set05-round1-q21-tossup` | flagged | 4 square roots | It gets the exponent. There is a box under the square root that is likely wrong, and square root is missed |
| `ms-set05-round13-q20-bonus` | flagged | 5 arrows and symbol codes | This has boxes as well |
| `ms-set05-round16-q06-tossup` | flagged | 5 arrows and symbol codes | This has boxes in the question |
| `ms-set05-round2-q25-bonus` | verified (transcribed) | 7 transcriptions | The question has exponenets taht arent'changed |
| `ms-set05-round8-q20-bonus` | flagged | 4 square roots | Exponent is fixed, still an issue with the square root around it |
| `ms-set05-round9-q10-bonus` | flagged | 5 arrows and symbol codes | This has a box in the PDF |
| `ms-set05-round9-q16-tossup` | flagged | 5 arrows and symbol codes | This has a box in the PDF |
| `ms-set06-round16-q20-tossup` | verified (transcribed) | 7 transcriptions | The exponenets are fixed but there is an issue with fractions in the answer |
| `ms-set06-round3-q25-bonus` | flagged | 6 fractions, pictures and leftovers | This gets the exponents but there is a fraction that is messed up |
| `ms-set06-round5-q04-bonus` | flagged | 6 fractions, pictures and leftovers | This question is messed up in many ways |
| `ms-set06-round5-q16-tossup` | flagged | 6 fractions, pictures and leftovers | This question is messed up in many ways |
| `ms-set07-ms-round-11-q07-tossup` | flagged | 6 fractions, pictures and leftovers | This has farction issues |
| `ms-set07-ms-round-4-q16-bonus` | flagged | 6 fractions, pictures and leftovers | This has a lot of issues |
| `ms-set08-round-10-a-q01-bonus` | flagged | 4 square roots | sq root |
| `ms-set08-round-14-a-q10-tossup` | flagged | 6 fractions, pictures and leftovers | (no note) |
| `ms-set08-round-3-a-q21-bonus` | flagged | 6 fractions, pictures and leftovers | The answer wasn't updated |
| `ms-set08-round-9-a-q15-bonus` | flagged | 6 fractions, pictures and leftovers | Lots of issues with this one |
| `ms-set08-round-9-a-q21-tossup` | flagged | 6 fractions, pictures and leftovers | why does this need review as the flag? |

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
| `ms-set03-round-13c-ms-q15-bonus` | flagged | 6 fractions, pictures and leftovers | Fixes subscript, but still issues with the rest |
| `ms-set03-round-15c-ms-q01-tossup` | flagged | 5 arrows and symbol codes | Fixes the subscript but not the arrow |
| `ms-set05-round1-q21-tossup` | flagged | 5 arrows and symbol codes | Fixes one issue, still has the box problem |
| `ms-set05-round8-q20-bonus` | flagged | 4 square roots | Still has a square root issue |
| `ms-set06-round10-q03-bonus` | flagged | 5 arrows and symbol codes | Fixes some but not the arrow |
| `ms-set06-round12-q12-tossup` | flagged | 6 fractions, pictures and leftovers | fixes the minus, but teh function fraction is not shown correctly |
| `ms-set06-round14-q05-bonus` | flagged | 5 arrows and symbol codes | subscripts are fixed, issues with arrows (one added, one dropped) |
| `ms-set06-round16-q06-tossup` | flagged | 6 fractions, pictures and leftovers | Wrong, should just be a fraction |
| `ms-set06-round16-q12-tossup` | verified (transcribed) | 7 transcriptions | Wrong, should just be a fraction |
| `ms-set06-round2-q04-bonus` | flagged | 6 fractions, pictures and leftovers | This should be a fraction, 1/4, not a sub / superscript issue |
| `ms-set06-round2-q10-tossup` | flagged | 6 fractions, pictures and leftovers | This should be a fraction, 1/6, not a sub / superscript issue |
| `ms-set06-round7-q02-tossup` | flagged | 6 fractions, pictures and leftovers | I don't see the answer updated or some of the choices |
| `ms-set06-round8-q21-bonus` | flagged | 5 arrows and symbol codes | Fixed the subscript, has an arrow issue |
| `ms-set06-round9-q04-bonus` | verified (transcribed) | 7 transcriptions | This is not correct at all. Needs different parsing |
| `ms-set07-ms-round-11-q19-bonus` | flagged | 6 fractions, pictures and leftovers | These are parsing the fractions wrong |
| `ms-set07-ms-round-14-q15-tossup` | flagged | 6 fractions, pictures and leftovers | These are parsing the fraction wrong |
| `ms-set07-ms-round-7-q09-tossup` | flagged | 5 arrows and symbol codes | Fixes sub script, still has an arrow issue |
| `ms-set07-ms-round-8-q09-bonus` | flagged | 6 fractions, pictures and leftovers | The answer is totally wrong, the parenthesis are meesed up |
| `ms-set08-round-10-a-q01-tossup` | flagged | 5 arrows and symbol codes | This has theta issues, but the subscripts are good |
