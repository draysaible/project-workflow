# project-workflow

Two agent skills that keep project files in order, whichever AI agent you work with.

- **`new-project`** sets up a new project with a fixed set of starter files: one place for rules, decisions, research, unfinished work and verified facts.
- **`project-files`** keeps every revision as you work: each stretch of work gets a dated session folder, chosen finals are saved as numbered versions, and `Finals/CURRENT.md` always tells you which file is the latest.

Built for architecture and design studio work (Rhino, AutoCAD, Photoshop files), but it works for any project that produces many revisions.

## The layout

```
My Project/
├── AGENTS.md          rules, read by the agent in every session
├── CLAUDE.md          just "@AGENTS.md", so Claude reads the same rules
├── notes.md           project brief, decisions, open questions
├── backlog.md         unfinished work only
├── const.md           fixed, verified facts (scale, site data, deadline…)
├── reports/           research reports, YYYY-MM-DD-topic.md
├── Sessions/
│   ├── 2026-11-20_1400_Floor_Plan/
│   │   ├── Plan_Rev01.dwg
│   │   ├── Plan_Rev02.dwg
│   │   └── Scripts/
│   └── 2026-11-24_0930_Sections/
└── Finals/
    ├── CURRENT.md     the current final of each type
    ├── Plans/
    │   ├── v01_2026-11-20_Plan_Rev02.dwg
    │   └── v02_2026-11-24_Plan_Rev05.dwg
    └── Model/
```

## How you use it

You don't need to remember any commands. Just talk to the agent:

| You say | What happens |
| --- | --- |
| "Create a new project for my studio assignment" | Starter files and folders are set up, and your description goes into `notes.md` |
| "Let's continue with the floor plan" | A new session folder is opened, starting from the latest final |
| "Rev03 looks good, make it the final" | Saved as the next version in `Finals/`, and `CURRENT.md` is updated |
| "Which version is current?" | Shows the current final of each type |
| "Tidy up the files" | Loose files in the project root are moved into the session folder |
| "Delete sessions older than 60 days" | Lists old sessions and their size, then deletes them after you confirm |

Safety rules built into the scripts:
- No command ever overwrites an existing file.
- Moves and deletions always show a dry run first.
- Deleting old sessions never touches the newest session or `Finals/`, skips folders with open files, sends folders to the Recycle Bin by default (Windows), and logs every deletion.

## Install

### Claude Code (plugin)

```
/plugin marketplace add draysaible/project-workflow
/plugin install project-workflow@project-workflow
```

Update later with `/plugin marketplace update project-workflow`.

### Claude Code (manual) or Codex

Copy the two folders inside `skills/` into your skills folder:

- Claude Code: `~/.claude/skills/`
- Codex: `~/.agents/skills/`

### Claude.ai

Zip each folder inside `skills/` separately (`new-project.zip`, `project-files.zip`) and upload them under **Settings → Capabilities → Skills**. The scripts need code execution to be enabled.

## Requirements

- Python 3.8 or later (`py -3` on Windows, `python3` on macOS/Linux)
- No third-party packages
- Sending deleted sessions to the Recycle Bin works on Windows. On macOS/Linux, `clean` only deletes permanently, and the agent asks you before it does.

## Customizing

- **Folder names:** change `SESSIONS` and `FINALS` at the top of `skills/project-files/scripts/files.py`, and `FOLDERS`/`FILES` in `skills/new-project/scripts/setup_project.py`. Update the folder names in the templates and both `SKILL.md` files to match.
- **Templates:** edit the files in `skills/new-project/assets/`. `{{PROJECT}}` and `{{DATE}}` are filled in automatically.
- **File types:** the type names (`Model`, `Plans`, `Renders`…) are only suggestions in `project-files/SKILL.md`; the agent uses whatever type folders your project already has.

## License

MIT
