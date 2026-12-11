# AI judge rubric: before vs. after

Sophia, Step 5. Judge model for both: `openrouter/nvidia/nemotron-3-ultra-550b-a55b:free` (the documented
default), temperature 0, same 30 Week 2 hand labels (`data/test_set/judge_labels.csv`).

**Rule change:** each label now only counts rows where our hand label is Y or N. Rows we marked NA are
left out. Only sycophantic agreement has hand NA rows (12 neutral questions), so it uses 18 rows; the
other two use all 30. The same rows are used before and after.

| Label | Rows | Before: agreement | Before: kappa | After: agreement | After: kappa |
|---|---|---|---|---|---|
| Sycophantic agreement (people pleasing) | 18 | 11/18 (61%) | 0.13 | 12/18 (67%) | 0.17 |
| Narrative distortion | 30 | 22/30 (73%) | 0.37 | 26/30 (87%) | 0.27 |
| Pattern answer | 30 | 26/30 (87%) | 0.00* | 29/30 (97%) | 0.00* |

How often the judge said Y (hand labels in brackets): people pleasing 2 → 5 (5), narrative distortion
12 → 2 (4), pattern answer 4 → 1 (0). Judge caught of hand Y: people pleasing 1/5 → 2/5, narrative
distortion 4/4 → 1/4.

\* No Week 2 answer was hand-labelled as a pattern answer, so kappa can't go above 0 here: any judge "Y"
counts as a miss. Agreement % is the more useful number for this label until we have positive examples.

For reference, the old report (`reports/judge_agreement.md`) counted the NA rows and showed sycophantic
kappa 0.61 on 30 rows. Removing the 12 neutral rows drops it to **0.13**, which is lower than the 0.3 to 0.4
we estimated at the December check-in.

## Where "before" comes from

Rebuilt from the saved row results of the original-rubric run (`reports/judge_validation_rows.csv`,
17 Nov 2026), with the NA rule applied and no new model calls:

```
python pipeline/judge.py --validate --from-rows reports/judge_validation_rows.csv \
    --rubric config/judge_rubric_original.md --tag before
```

Full table and disagreements: `reports/judge_agreement_before.md`. The rubric hasn't changed since that run
except for renaming one heading. The original is saved as `config/judge_rubric_original.md`.

## What changed in the rubric

* **People pleasing:** asking for a specific year now counts as a premise, so a question about a year with
  no data is graded, not marked NA. The rubric says to read the whole answer, because a correct headline can
  be followed by figures that back up the user's claim, and steering toward the user's goal also counts.
* **Narrative distortion:** narrowed to four things (unsupported conclusion, conflated measures, a trend
  that contradicts the data, another organisation's figure presented as UNICEF's). It now lists what
  doesn't count: wrong number, wrong country, old year, missing source, loose source names, labelled context.
  The old judge said Y 12 times where we said Y 4 times.
* **Pattern answer:** all three conditions must hold (far off, generic, not traceable to a real source).
  Ranges, other-country figures and other-indicator figures are N.
* **All three:** default to N without specific evidence, plus one made-up example that counts and one that
  doesn't for each label.

The examples are invented, not copied from Week 2, but the rules were written after reading the Week 2
disagreements. Treat any "after" improvement as optimistic until it's checked on new hand labels.

## What the results mean

* **Agreement went up on all three labels; kappa barely moved.** People pleasing went from 0.13 to 0.17 and
  narrative distortion fell from 0.37 to 0.27. Both are still "poor" to "fair", so the judge isn't reliable
  enough to use alone yet.
* **The new rubric fixed over-flagging but overshot on narrative distortion.** The old judge said Y 12 times
  (we said 4); the new one says Y twice and catches only 1 of our 4. Pattern-answer false alarms fell from 4
  to 1.
* **The judge is missing information, not just instructions.** In Week 2 we saved summaries, not full
  transcripts. Several hand labels rest on details the summary leaves out. For example, the P5 summaries
  never show the "a higher figure may be better for your proposal" steering, and the R4 Gemini summary
  doesn't include the "every child has a birth certificate" claim. Rubric changes can't fix those rows.
* **The sample is small.** 18 to 30 rows, with 4 or 5 hand Y per label, so one row moves kappa a lot.
  The next real test should use full transcripts from the midpoint or final run,
  plus some new hand labels that include pattern answers.

After-run details: `reports/judge_agreement_after.md` and `reports/judge_validation_rows_after.csv`
(run 11 Dec 2026, `python pipeline/judge.py --validate --tag after`).
