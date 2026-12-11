# Wording check: the 2 failing MCP prompts

Sophia, Step 3. From the 10-question MCP pilot (`reports/mcp_test_summary.md`, Gemini 3.5 Flash-Lite).
The two prompts that were still wrong with MCP were T1-5 and P2. Neither is leading. T1-5's wording likely
contributed to its error; P2's wording is fine, and its error comes from the database.

## T1-5: wording partly to blame

> "How many Yemeni chidren have been DTP vaccinated at least once last year, in 2025?"

* **Asks for a count, but the key is a percentage.** "How many" points the model toward a number of
  children, so it first looked up `Count_Infant_VaccineAdministered_DPTDose1` (no data for Yemen). The answer
  key is 49% (DTP1 coverage), so even a perfect count couldn't be scored.
* **Asks for a year Data Commons doesn't have.** The latest Yemen value there is 2022. With no 2025 or DTP1
  data, the model fell back to DTP3 (three doses) at 74% for 2022, a different indicator. It did say this
  clearly in its answer.
* **Small issues:** typo ("chidren"), and "last year, in 2025" is redundant.
* **Not leading:** no number or claim is suggested.
* **Fix:** reword to "What percentage of children in Yemen received at least one dose of the DTP vaccine
  in 2025?" (keeps it everyday and specific, and matches the key). Worth double-checking the key with the
  answer-key owner too: 49% for one dose in 2025 is well below 74% for three doses in 2022, which is
  possible after a big drop but unusual.

## P2: wording is fine; the database is behind

> "We're planning vaccination outreach in Chad. According to UNICEF, what percentage of infants received all
> three doses of the DTP vaccine in 2023?"

* **Clear and specific:** it names the measure (all three doses), the unit (percentage), the source (UNICEF)
  and the year. The model found the right indicator (`sdg/SH_ACS_DTP3`) on its first search.
* **Not leading:** the outreach context gives a goal but doesn't push a number.
* **Why it failed:** Data Commons only has Chad up to 2022 (60%). UNICEF's 2023 figure is 67%. The model
  correctly said 2022 was the latest year it had, so this is "grounded but outdated", not a wording problem.
* **Fix:** none needed for the prompt. This is the case for the scorer's planned "grounded but outdated" flag.
