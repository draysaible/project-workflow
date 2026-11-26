# {{PROJECT}}

Rules live only in this file. `CLAUDE.md` reads it through the line `@AGENTS.md`, so the two never drift apart. Write rule changes here; do not add rules to `CLAUDE.md`. This file is read in every session, so keep it short.

## Files

- `backlog.md` · Read it at the start of a session and mention any open items. If work is left unfinished, add an item and fill in `Where it stopped` and `Next step`. When the work is done, delete the item.
- `notes.md` · Decisions and the project brief. Update it when a decision is made. Never record a suggestion the user has not approved as a decision.
- `const.md` · Fixed, verified facts. If you are unsure of a value, do not guess; check here first.
- `reports/` · Research reports. When a topic needs more context, look here first. Move decisions that come out of a report into `notes.md` and keep the report as the source.

## File layout

- When production resumes on a new day or after a break of a few hours, open `Sessions/YYYY-MM-DD_HHMM_<task>/`. Start from a copy of the latest final in `Finals/CURRENT.md`. Keep every in-between revision in that folder in order, and put scripts under `Scripts/`.
- Save the final the user chose as the next version, `Finals/<Type>/vNN_YYYY-MM-DD_<original name>`, and update `CURRENT.md`. Never delete earlier versions. If no final came out, do not add a version.
- Do not leave loose files in the project root. The `project-files` skill runs this flow.

## Project rules

