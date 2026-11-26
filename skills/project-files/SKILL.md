---
name: project-files
description: Runs the Sessions/ and Finals/ file workflow in a project - opens a dated session folder when work starts, saves the chosen final under Finals/<type>/ with a version number, updates CURRENT.md, sweeps loose root files into the session folder, and deletes old sessions after a set time. Use it on your own when a project whose root has Sessions/ or Finals/ starts production, when a final is chosen, and when a meaningful piece of work ends. Triggers - "open a session", "save the final", "make this the final", "close the session", "tidy up the files", "which version is current", "delete old sessions", "free up space", "/project-files". Do not use for - setting up a new project (new-project), or reorganizing a messy project from scratch for the first time (draw up a mapping plan and get the user's approval first).
---

# Project files

Goal: no in-between revision gets lost, whichever agent you work with, and the latest verified version can be found at a glance.

```
<project>/
  Sessions/YYYY-MM-DD_HHMM_<task>/   every in-between revision of one stretch of work
      Scripts/                       scripts written in that session
  Finals/<Type>/vNN_YYYY-MM-DD_<original name>   chosen finals, versioned
  Finals/CURRENT.md                 the current file of each type
```

Types depend on the project. Architecture projects typically use `Model`, `Plans`, `Sections`, `Elevations`, `SitePlan`, `Diagrams`, `Renders`, `PhysicalModel`, `Reports`; software or writing projects might use `Build`, `Docs`, `Draft`. If the project already has a type folder, use it before creating a new one.

The script lives in this skill's folder. Run it in the project root, or pass another root with `--project`. Use `py -3` on Windows and `python3` on macOS/Linux:

```
py -3 <skill>/scripts/files.py status
py -3 <skill>/scripts/files.py open --task "Support check"
py -3 <skill>/scripts/files.py final --file "Sessions/.../Model_X.3dm" --type Model --note "Floor 2 + supports"
py -3 <skill>/scripts/files.py sweep              # dry run, then --apply
py -3 <skill>/scripts/files.py clean --days 60    # dry run, then --apply [--permanent]
```

The script never overwrites an existing file. `clean --apply` is the only command that deletes files.

## Flow

1. **Starting.** Run `status`. If it is a new day, or production resumes after a break of a few hours, open a session folder with `open`. If the same stretch of work continues, use the latest session. Start from the latest final in `CURRENT.md`. Do not edit a final in place: copy it into the session folder and edit the copy.
2. **Working.** Save every in-between revision, script, preview and verification copy in the session folder. Number them in order (`_Rev01`, `_Rev02` …). Do not leave files in the project root.
3. **Final.** A final is the file the user chose or approved. If it is unclear which one, ask. Save it with `final` and put a short description in `--note`. Never make a verification or trial copy the final. If no final came out of the session, do not add a version. After saving, tell the user the final's new path.
4. **Closing.** When a meaningful piece of work ends, run `status`. If there are loose files in the root, dry-run `sweep` first, then run it with `--apply`.

## Deleting old sessions

Use `clean` when the user says "delete old sessions" or "free up space", or asks for sessions older than some time to be deleted.

- **What gets deleted.** Folders under `Sessions/` that have a newer session after them, and whose name date and latest file change are both older than `--days` days. The default is 30 days; if the user named a period, pass it with `--days`. The newest session and `Finals/` are never touched. A folder with an open file inside is skipped.
- **Dry run first.** Always run it without `--apply` first, show the user the list and the total size, and wait for a clear yes. Sessions opened on the same day for separate topics are not continuations of each other. If such a topic was never saved to `Finals/`, its latest revision exists only in that folder. Point those out to the user separately.
- **Recycle Bin by default.** Deleted folders can be restored. Disk space is only freed once the bin is emptied; tell the user. `--permanent` deletes outright and cannot be undone. Use it only when the user explicitly says "delete permanently". The Recycle Bin is Windows only; on macOS/Linux ask the user before using `--permanent`.
- **Log.** Every deletion is written to `_Deletion_Log.csv` in the project root.

## Limits

- Do not move a file that is open in Rhino, AutoCAD, Photoshop or a similar program. Ask for it to be closed first.
- Full paths inside old scripts break after a move. Treat scripts as a historical record; do not bulk-fix their paths.
- Reorganizing a messy project from scratch is not part of this flow. First draw up an old → new mapping plan, get the user's approval, and keep a move log (`_Move_Log_<date>.csv`) in the project root.
- If the project's own `AGENTS.md` or `CLAUDE.md` asks for a different layout, follow it.
