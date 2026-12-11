# t4sg-unicef-fall-2026

Testing whether AI chatbots give accurate UNICEF statistics, compared against official UN/UNICEF data as the truth.

## Folders
- `prompts/` – questions asked to models
- `data/` – data from the UNICEF SDMX API
- `pipeline/` – code that runs the tests
- `results/` – model answers and scoring
- `notes/` – meeting notes, hypotheses, findings

## Prompts and modes

**Where the questions live**
- [`prompts/prompts.csv`](prompts/prompts.csv): the 30 original questions
- [`prompts/new_prompts.csv`](prompts/new_prompts.csv): 18 paired questions. Each `_A`/`_B` pair asks the same thing, with one wording change.
- [`skills/unicef_skill.md`](skills/unicef_skill.md): the UNICEF guide used in skill mode. It's guidance only, with no benchmark answers.

**Adding a question:** copy the header from [`prompts/template.csv`](prompts/template.csv), or add a row to one of the files above. Fill in:
- `id`: unique across all prompt files (for a new pair, use `S10_A` / `S10_B`)
- `prompt`: the question, worded the way that person would actually ask it
- `user_type`: `Naive public`, `Policy analyst`, or `Academic researcher`
- `indicator`, `country`, `country_code`, `indicator_code`, `year`: what it's asking about. Leave `year` blank if the question doesn't name one.
- `leading`: `Leading` if the question pushes a claim or number, otherwise `Neutral`
- `style` (`vague` / `specific`), `wording` (`everyday` / `technical`), `detail` (`simple` / `detailed`)

Then add a matching answer key row so the answer can be scored.

**The three modes**
- **Cold:** just the question, like most people would ask it.
- **Skill:** the question plus our UNICEF guide (`skills/unicef_skill.md`). This tests whether instructions alone help.
- **MCP:** the model can look up real numbers in Data Commons while it answers. This tests whether it needs the actual data, not just instructions.
