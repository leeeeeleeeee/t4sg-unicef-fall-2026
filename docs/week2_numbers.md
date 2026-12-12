# Week 2 numbers: 52% by hand vs. 62% by the scorer

## Paragraph for the final report

In Week 2 we asked 30 questions to 3 chatbots (Claude, ChatGPT and Gemini), for 90 answers, and graded them by
hand. Three answers (question N2) were never graded, so 87 were. By hand, we marked 45 of the 87 Correct (52%).
When the automated scorer re-graded the same answers against an answer key re-checked against UNICEF's
database, 56 were Correct: 64% of the 87 graded answers, or 62% if the 3 ungraded answers are counted as
misses. The 11-answer difference has two sources. First, our original answer key had errors (+5 net): six
answers were right all along, because for Chad (P2) the key used the 2025 vaccination value instead of the 2023
value the question asked for, and for Ethiopia (R5) it used wasting instead of underweight; one answer dropped
from Correct to Close when a key value was corrected (Belize). Second, the scorer applies the rules the same way
every time (+6): by hand we sometimes marked an exact answer "Close" because its source was weak (a separate
score), or did not give credit for a narrow range that contained the official value. One of these six (a Kenya
answer inside a very wide UNICEF uncertainty range) is debatable and is flagged for review. The scorer keeps the
number, year and source separate, as our scoring guide says. Overall the scorer agrees with our hand
grades on 71 of 87 answers (82%), and every disagreement is explained in `reports/scorer_validation.md`.

## Breakdown (45 to 56 Correct)

| Change | Answers | Why |
|---|---|---|
| Wrong by hand, Correct by scorer | 6 | **Answer key error.** P2 (Chad DTP3 2023 is 67%; key had 71%, the 2025 value): Claude, ChatGPT, Gemini. R5 (Ethiopia underweight is 21.2%; key used wasting, 6.8%): Claude, ChatGPT, Gemini. |
| Close by hand, Correct by scorer | 2 | **Within 1 point** but downgraded by hand for other reasons: T1-2 Claude (33% vs 33.2%), T3-5 ChatGPT (2.2% vs 2.1%). |
| Close by hand, Correct by scorer | 2 | **Narrow range containing the official value**: R2 Gemini (85-88%, official 87%), R3 Gemini (27-30%, official 27.6%). |
| Close by hand, Correct by scorer | 1 | **Headline right, other figures wrong**: T2-4 Claude gave the correct 2-point gap but also a wrong 6.7 elsewhere. |
| Wrong by hand, Correct by scorer | 1 | **Inside a very wide UNICEF range**: T3-5 Claude (0.8%; official 2.1%, range -0.1 to 4.3). The scorer flags this row (`wide_range`); arguably still wrong. |
| Correct by hand, Close by scorer | -1 | **Corrected key value**: T1-3 Gemini (94.2% vs corrected 95.4%; key had 95.1%). |
| **Net** | **+11** | 45 to 56: answer-key corrections +5 (6 up, 1 down), consistent rules +6 |

## Corrections to how we described this before

- **"62%" uses 90 as the denominator**, which counts the 3 never-graded N2 answers as misses. The like-for-like
  comparison on the same 87 answers is **52% vs. 64%**.
- **Portal lag does not explain any of the gap.** The 2 answers that match a newer UNICEF figure (T1-3 Claude and
  ChatGPT, Belize MICS7 2024) are scored "Portal lag", not Correct. The post-midpoint update says the scorer
  "gives credit for ... answers newer than the portal"; it gives them their own category instead.

Reproduce: `python pipeline/validate_scorer.py` (agreement) and the scored file
`reports/week2_rescored_with_corrected_key.csv`.
