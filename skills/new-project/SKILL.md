---
name: new-project
description: Sets up the starter files of every new project - AGENTS.md, CLAUDE.md, notes.md, reports/, backlog.md, const.md, plus the Sessions/ and Finals/ folders. Use it when the user starts a new project, assignment, presentation, drawing or piece of software from scratch. Triggers - "create a new project", "start a new project", "set up a project folder", "I'm starting a project from scratch", "set up a folder for this assignment", "/new-project"; use it even if the user does not list the file names. Do not use for - continuing work in an existing project (project-files).
---

# New project

Goal: whichever agent opens the project, it finds the project's rules, decisions, sources, unfinished work and fixed facts in the same place. Each file has one job; information kept in two files drifts apart over time.

## What gets set up

| File | Job |
| --- | --- |
| `AGENTS.md` | Rules, and when to read the other files. The single source of rules |
| `CLAUDE.md` | Only the line `@AGENTS.md`. Claude reads the same rules through it |
| `notes.md` | Decisions and the project brief |
| `reports/` | Research reports, named `YYYY-MM-DD-topic.md` |
| `backlog.md` | Unfinished work only |
| `const.md` | Fixed, verified facts |
| `Sessions/` | In-between revisions of each stretch of work, in `YYYY-MM-DD_HHMM_<task>/` folders |
| `Finals/` | Chosen finals, versioned as `<Type>/vNN_YYYY-MM-DD_<original name>`. `CURRENT.md` points to the current file of each type |

## Setup

1. **Decide the name and location.** Take them from the conversation or the working folder; ask only for what is missing. Do not set up the project inside a notes vault (such as Obsidian) or a synced system folder unless the user asks for it.
2. **Run the script.** From this skill's folder:

   ```
   py -3 scripts/setup_project.py --target "PROJECT_FOLDER" --name "Project name"
   ```

   Use `python3` on macOS and Linux. The script never overwrites an existing file. If Python is not available, write the templates under `assets/` by hand with the same names and fill in `{{PROJECT}}` and `{{DATE}}`.
3. **Handle skipped files.** A file shown as `skipped` already existed. If `AGENTS.md` was skipped, keep its existing rules and add whatever is missing from the template's "Files" section. If `CLAUDE.md` was skipped and does not contain `@AGENTS.md`, do not delete its rules; ask the user how to merge them.
4. **Check the file layout.** The script creates the `Sessions/` and `Finals/` folders, and the layout rule is written in the template `AGENTS.md`. If `AGENTS.md` was skipped, add the "File layout" section to the existing file. In later sessions the `project-files` skill runs this layout.
5. **Take the first brain dump.** If the user described the project, organize what they said into `notes.md`. If not, ask them to write down what they have in mind, however messy. Talk through unclear points before adding anything. Never invent a measurement, date or decision the user did not give; put open points under "Open questions".
6. **Report.** Give the folder path and list the files that were created and skipped.

## Limits

- `AGENTS.md` is read in every session. The longer it gets, the more the agent's attention is diluted; move details into the relevant file.
- Do not set up a separate log of finished work, role notes, `.gitignore`, `.env.example` or a GitHub repository. Add them only if the user asks.
