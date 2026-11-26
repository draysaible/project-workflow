"""Sets up the starter files of a new project. Never overwrites an existing file."""
import argparse
import datetime
import sys
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parent.parent / "assets"
FILES = [
    "AGENTS.md",
    "CLAUDE.md",
    "notes.md",
    "backlog.md",
    "const.md",
    "reports/README.md",
    "Finals/CURRENT.md",
]
FOLDERS = ["Sessions", "Finals"]


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")

    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--target", required=True, help="Project folder")
    p.add_argument("--name", help="Project name (default: folder name)")
    a = p.parse_args()

    target = Path(a.target).expanduser().resolve()
    if target.exists() and not target.is_dir():
        print(f"STOPPED: target is not a folder ({target}).", file=sys.stderr)
        return 2

    name = a.name or target.name
    today = datetime.date.today().isoformat()
    print(f"Project: {name}\nFolder: {target}")
    for folder in FOLDERS:
        path = target / folder
        if path.is_dir():
            print(f"skipped  {folder}/ (already exists)")
        else:
            path.mkdir(parents=True)
            print(f"created  {folder}/")
    for relative in FILES:
        text = (TEMPLATES / relative).read_text(encoding="utf-8")
        text = text.replace("{{PROJECT}}", name).replace("{{DATE}}", today)
        out = target / relative
        out.parent.mkdir(parents=True, exist_ok=True)
        try:
            with open(out, "x", encoding="utf-8", newline="\n") as f:
                f.write(text)
            print(f"created  {relative}")
        except FileExistsError:
            print(f"skipped  {relative} (already exists)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
