# The two MCP failures: prompt, database, or model?

In the 10-question pilot (Gemini 3.5 Flash-Lite with the Data Commons MCP server), 8 of 10 answers were Correct
with MCP. The two Wrong answers were T1-5 (Yemen) and P2 (Chad). I reran each 3 times on the same free model,
with full tool logs (`results/mcp_failures_rerun/`), and queried Data Commons directly without the model to
check what the database holds. Following the client's method, each failure is traced by elimination: the
user prompt, the database, or the model.

**Both failures come mainly from the database.** In both cases the model asked for the right country and
indicator. The data it needed wasn't there: one indicator is missing, and the other stops at an older year.

---

## T1-5 (Yemen): the database doesn't have the indicator or the year

**Question:** "How many Yemeni chidren have been DTP vaccinated at least once last year, in 2025?"
**UNICEF answer:** 49% received at least one DTP dose (DTP1) in 2025 (WHO/UNICEF estimates, 2025 revision).

**What happened:** in the pilot and in all 3 reruns, the model searched for DTP data and **asked for a DTP1
variable for Yemen, which came back empty** every time. It also fetched DTP3 coverage, which only goes to 2022. In all
three reruns it said 2025 data wasn't available. Two of them then gave DTP3's 2022 value (74%) "for reference";
the scorer takes that as the headline, so they score Wrong. One gave no number.

**Database check:** public Data Commons has **no DTP1 coverage series for Yemen**. Its vaccination indicators
for Yemen are DTP3, PCV3 and MCV2, the DTP1 count variable is empty, and the newest year is 2022.

**Verdict:**
- **Database (main cause):** neither the indicator (DTP1) nor the year (2025) is in Data Commons.
- **Prompt (contributes):** it asks "how many" (a count) but the answer key is a percentage, mentions
  "last year" and 2025 together, and has a typo ("chidren").
- **Model (minor):** it behaved reasonably, saying the data was missing, but it presented a different
  indicator's number prominently enough to be read as the answer.

**Fixes:**
1. Point the MCP server at the **UN System Data Commons**, which carries UNICEF's own series. It returns UNICEF's
   exact 2024 value for Bangladesh under-5 mortality (30.498), where public Data Commons has 28.8 from 2022. I
   couldn't confirm it has DTP1 under the variable names I tried, so test this first.
2. Reword the prompt: "What percentage of children in Yemen received at least one dose of DTP vaccine in
   2025?" (for Sophia and Anya).
3. Scoring: when an answer says the data is unavailable and only offers a different indicator "for reference",
   score it No number with an indicator mix-up, not Wrong (proposed rule).

## P2 (Chad): the database is a year behind and on an older estimate

**Question:** "We're planning vaccination outreach in Chad. According to UNICEF, what percentage of infants
received all three doses of the DTP vaccine in 2023?"
**UNICEF answer:** 67% in 2023 (WHO/UNICEF estimates, 2025 revision).

**What happened:** in the pilot and in both valid reruns the model searched, requested the correct indicator
(DTP3 coverage, `sdg/SH_ACS_DTP3`) for Chad, and answered **60%, clearly labelled as 2022, the latest available
year**, citing the UN SDG database / WHO-UNICEF reporting. (The third rerun failed with a temporary "service
unavailable" error from Google's free tier, not a model problem.) The scorer marks these Wrong and flags them
`grounded_but_outdated`.

**Database check:** the Data Commons series for Chad **ends in 2022**, and its 2022 value (60%) is from an
**older estimate round**: UNICEF's current figures are 66% for 2022 and 67% for 2023.

**Verdict:**
- **Database (cause):** it lacks the year asked, and its newest value is out of date.
- **Prompt:** fine. It's specific about country, indicator and year.
- **Model:** fine. Right indicator, right country, number taken from the tool, year and source disclosed.
  It could have said more plainly that 2023 wasn't available.

**Fixes:**
1. Same database fix: use the **UN System Data Commons** (UNICEF's current estimates), or a Data Commons
   source that ingests the latest WHO/UNICEF revision.
2. Report these answers separately: the new `grounded_but_outdated` flag separates "the model did the right
   thing with stale data" from a model error. In the pilot, 7 of 10 MCP answers are grounded but outdated,
   including some that still score Correct (e.g. Nigeria 107.2 for 2022 vs. UNICEF's 115.6 for 2024).
3. Runner: retry on temporary "service unavailable" errors, so a rerun isn't lost (for Lily's MCP runs).

---

**What this means for the MCP result:** the 40% to 80% gain comes from the model using the database well.
The remaining errors come from what the database contains. Switching to a source with UNICEF's current data
is the single change most likely to raise MCP accuracy further.

Reproduce: `python pipeline/mcp_test.py --ids T1-5 P2 --repeats 3 --out-dir results/mcp_failures_rerun`, then
`python pipeline/scorer.py results/mcp_failures_rerun/results.csv --answer-key data/test_set/week2_answer_key.csv --prompts data/test_set/week2_prompts.csv`.
