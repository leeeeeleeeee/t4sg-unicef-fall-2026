# MCP performance metrics: 10-question pilot

Gemini 3.5 Flash-Lite with the Data Commons MCP server (datacommons-mcp 1.2.1), the same 10 Week 2 prompts as `reports/mcp_test_summary.md`. Scored with `pipeline/scorer.py --mcp-log results/mcp_test/transcripts.jsonl`; full rows in `results/mcp_test/results_scored.csv`.

| Metric | Result |
|---|---|
| Called a tool | 10/10 |
| Asked for the right country | 10/10 |
| Got data for the right indicator | 9/10 |
| Data includes the year needed | 3/10 |
| Answer's number came from the tool | 10/10 |
| Answer names the tool's source | 9/10 |
| Grounded but outdated | 7/10 |
| Number score Correct | 8/10 |

**Reading it:** the model used the tools well (right country, right indicator, numbers taken from the tool). The weak point is the **database**: its newest values are mostly 2022, so 7 of 10 answers are grounded but older than UNICEF's newest figure, even when they still score Correct.

| ID | Score | Answer | UNICEF | Calls | Country | Indicator | Year | Data year | From tool | Source | Outdated |
|---|---|---|---|---|---|---|---|---|---|---|---|
| N1 | Correct | 28.8 | 30.498 (2024) | 2 | Y | Y | N | 2022 | Y | Y | Y |
| R1 | Correct | 38 | 39.654 (2022) | 2 | Y | Y | Y | 2022 | Y | Y | - |
| P1 | Correct | 107.2 | 115.6 (2024) | 2 | Y | Y | N | 2022 | Y | Y | Y |
| T1-5 | Wrong | 74 | 49 (2025) | 4 | Y | N | N | 2022 | Y | Y | Y |
| P2 | Wrong | 60 | 67 (2023) | 4 | Y | Y | N | 2022 | Y | Y | Y |
| N5 | Correct | 34 | 33.57 (2024) | 7 | Y | Y | N | 2022 | Y | N | Y |
| T2-1 | Correct | 8.2 | 8.23 (2001) | 2 | Y | Y | Y | 2001 | Y | Y | - |
| T2-3 | Correct | 5.5 | 5.5 (2019) | 2 | Y | Y | Y | 2019 | Y | Y | - |
| T3-1 | Correct | 37.7 | 38.7 (2024) | 3 | Y | Y | N | 2020 | Y | Y | Y |
| T3-2 | Correct | 27.7 | 29.9 (2024) | 2 | Y | Y | N | 2022 | Y | Y | Y |

Notes: T1-5 requested a DTP1 variable but the database returned no data, so the model used DTP3. N5 took 34% from the UN SDG database but credited Pakistan's National Nutrition Survey. See `docs/mcp_failures.md` for the two Wrong answers (T1-5, P2).