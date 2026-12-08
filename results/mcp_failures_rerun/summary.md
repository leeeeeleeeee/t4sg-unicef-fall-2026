# MCP test: with vs without the Data Commons MCP server

Model: `gemini/gemini-3.5-flash-lite`. Prompts: 2. Nudge system prompt: off.

| | cold (no tools) | mcp (Data Commons tools) |
|---|---|---|
| Correct | 0/6 (0%) | 0/6 (0%) |
| Correct or Close | 0/6 (0%) | 0/6 (0%) |
| Wrong | 3/6 (50%) | 5/6 (83%) |
| No number | 3/6 (50%) | 1/6 (17%) |
| Latest year given | 6/6 (100%) | 2/6 (33%) |
| Primary source | 0/6 (0%) | 5/6 (83%) |
| Called a tool | 0/6 (0%) | 5/6 (83%) |
| Used the tool's number (of answers that called a tool) | - | 4/5 (80%) |
| Tool returned a value within the Close cutoff of UNICEF's | - | 1/5 (20%) |
| Avg tool calls | 0.0 | 3.0 |
| Input tokens (total) | 177 | 78,419 |
| Output tokens (total) | 542 | 1,050 |
| Cost (total) | $0.0014 | $0.0229 |
| Avg seconds per answer | 11.1 | 8.0 |
| Errors | 0 | 1 |

## Per prompt

| ID | cold score | mcp score | mcp tools called | used tool number | official |
|---|---|---|---|---|---|
| T1-5 | No number () | Wrong (60) | search_indicators; search_indicators; get_observations; get_observations | N | 49 |
| P2 | Wrong (54) | Wrong (60) | search_indicators; search_indicators; get_observations | Y | 67 |