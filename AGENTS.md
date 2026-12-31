# Rules

Read DESIGN.md before making changes.

## Commands
This project uses `uv` for Python dependency management (`pyproject.toml` and `uv.lock`). **Do not use `pip` or `requirements.txt`.**

- **Install dependencies:** `uv sync --locked`
- Test: pytest
- Lint: ruff check .

## Rules
- Make one small change at a time.
- Never edit or delete existing tests without asking.
- Ask before adding a dependency or changing the design.
- Never commit secrets or data files.
- Tell me when your code is ready to be committed so i can review it and commit it myself.
- Run tests and lint before saying you're done.