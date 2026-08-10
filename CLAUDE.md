# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Spendly is a Flask-based personal expense tracker ("Track every rupee"). It is currently a **teaching scaffold**: routing, templates, and styling are built, but the data layer and most business logic are intentionally stubbed out to be implemented step-by-step (see the numbered `# Step N` comments in `app.py` and `database/db.py`).

## Commands

Windows venv (PowerShell), from the project root:

```powershell
venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py          # runs the dev server on http://127.0.0.1:5001 (debug=True)
```

Git Bash / POSIX shell:

```bash
source venv/Scripts/activate
pip install -r requirements.txt
python app.py
```

Testing: `pytest` and `pytest-flask` are in `requirements.txt`, but no test suite exists yet — there is no `tests/` directory. When adding tests, use `pytest-flask` fixtures (e.g. a `client` fixture built from the `app` object in `app.py`).

## Architecture

- **Single-file routing**: all routes are defined directly in `app.py` — there are no blueprints. Follow this pattern (flat routes in `app.py`) unless the project grows enough to warrant blueprints.
- **Data layer**: `database/db.py` is the designated home for all SQLite access. It's meant to hold exactly three functions, per its header comment:
  - `get_db()` — returns a SQLite connection with `row_factory` and foreign keys enabled
  - `init_db()` — creates tables with `CREATE TABLE IF NOT EXISTS`
  - `seed_db()` — inserts sample dev data
  No ORM is used — raw `sqlite3` only. The resulting DB file (`expense_tracker.db`) is gitignored.
- **Templates**: server-rendered Jinja2 in `templates/`, using inheritance from `base.html` (defines `title`, `head`, `content`, `scripts` blocks, plus the shared navbar/footer). Page templates (`landing.html`, `login.html`, `register.html`, `terms.html`, `privacy.html`) `{% extends "base.html" %}` and fill in `content`.
- **Auth forms already POST, but no POST handlers exist yet**: `login.html` and `register.html` submit to `/login` and `/register` via `method="POST"` and expect an `error` template variable to render inline validation messages — but `app.py` only defines `GET` handlers for those routes today, so submitting either form currently 405s. When implementing auth, add `POST` handlers to the *same* route functions (Flask allows multiple methods on one view) rather than creating separate view functions.
- **Stub routes**: `/logout`, `/profile`, `/expenses/add`, `/expenses/<id>/edit`, `/expenses/<id>/delete` currently return plain "coming in Step N" strings instead of rendering templates. Replace these bodies in place as each step is implemented; don't restructure the route table.
- **Static assets**: plain CSS (`static/css/style.css`) and vanilla JS (`static/js/main.js`, currently empty) — no framework, no bundler, no build step. Reference assets via `url_for('static', filename=...)` as done in `base.html`.
- **Currency**: all monetary values are in INR (₹), not USD — see the ₹ symbol already used in `templates/landing.html`. Use ₹ formatting for any expense amounts, mock data, or currency display added later.
