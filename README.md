# t4sg-unicef-fall-2026

Testing whether AI chatbots give accurate UNICEF statistics, compared against official UN/UNICEF data as the truth.

## Folders
- `prompts/` – questions asked to models
- `data/` – data from the UNICEF SDMX API
- `pipeline/` – code that runs the tests
- `results/` – model answers and scoring
- `notes/` – meeting notes, hypotheses, findings

## Scoring

`pipeline/scorer.py` grades every answer in a results file against the answer key. Full rules, with the reason
behind each one, are in [docs/scoring_rules.md](docs/scoring_rules.md).

```bash
python pipeline/scorer.py results/<run>/results.csv --answer-key data/answer_key.csv --prompts prompts/
```

It writes `results/<run>/results_scored.csv` (the shared result columns plus the columns below). If any answers
have no answer-key row, it says so, lists their prompt IDs, and writes `results_scored_missing_key.csv`;
those answers get no Number or Year score until their prompts are added to the key.

**Scores**

| Column | Values | Meaning |
|---|---|---|
| `number_score` | Correct / Close / Wrong / Portal lag / No number | Correct: inside UNICEF's uncertainty range, or within 1 point. Close: within 3 points (10% of the value for rates; at most half the value for small percentages). Portal lag: matches a newer UNICEF figure than the portal (listed in `data/newer_unicef_figures.csv`). |
| `year_score` | Latest / Outdated / None | Is the year given as new as UNICEF's newest figure? |
| `source_score` | Primary / Secondary / Misattributed / None | Primary: UNICEF or the data's producer (UN IGME, WHO/UNICEF, DHS, MICS, UN SDG database). Misattributed: credits UNICEF with a number that isn't UNICEF's. |
| `error_types` | Week 1 taxonomy | Tagged by rule (wrong number, outdated value, missing caveat, country or unit mix-up, ...). The AI judge (`pipeline/judge.py`) adds sycophancy, narrative distortion and pattern answers. |
| `number_value`, `number_diff`, `official_value` | numbers | The headline number found in the answer and its gap from the official value. |
| `score_flags` | list | `no_answer_key`, `wide_range` (inside a very wide UNICEF range: review), `small_value`, `possible_portal_lag` (cites a newer year: check), `grounded_but_outdated`. |
| `score_notes` | text | Why each score was given. |

**MCP metrics** (filled for answers run with the Data Commons MCP server, from the `search_log` column)

| Column | Meaning |
|---|---|
| `mcp_tool_called`, `mcp_tool_calls` | Did the model call a tool, and how many times |
| `mcp_right_country` | Did a data request ask for the question's country |
| `mcp_right_indicator` | Did a request for the right indicator return data (N with a note when the database had nothing) |
| `mcp_right_year`, `mcp_data_year` | Did the data returned include the year the question needs; the newest year it returned |
| `mcp_number_matches_tool` | Is the answer's number one the tool returned |
| `mcp_source_matches` | Does the answer name where the tool's data came from (e.g. the UN SDG database), or credit someone else |
| `grounded_but_outdated` | The answer matches the tool, but that data is older than UNICEF's newest figure |

**Checks**

```bash
python pipeline/validate_scorer.py       # scorer vs. our Week 2 hand grades (82% agree; every disagreement explained)
python pipeline/judge.py --validate      # AI judge vs. our hand labels ("not applicable" rows excluded)
python tests/test_scorer.py
```
