"""Project file workflow: Sessions/ and Finals/.

Commands (run in the project root, or pass --project):
  status                       loose files in the root, latest session, CURRENT table
  open --task "Plan check"     creates Sessions/YYYY-MM-DD_HHMM_<task>/
  final --file PATH --type Model [--note "..."] [--copy]
                               saves the final as Finals/<type>/vNN_YYYY-MM-DD_<name>
                               and updates CURRENT.md (default: move)
  sweep [--session FOLDER] [--apply]
                               moves loose root files into a session folder (default: dry run)
  clean [--days 30] [--apply] [--permanent]
                               deletes session folders that are older than --days and have a
                               newer session after them (default: dry run). Deleted folders go
                               to the Recycle Bin; --permanent deletes them outright. Never
                               touches the newest session or Finals/.
Only `clean --apply` deletes files. No command overwrites an existing file.
"""
import argparse
import csv
import datetime as dt
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

SESSIONS, FINALS = "Sessions", "Finals"
DELETION_LOG = "_Deletion_Log.csv"
ROOT_ALLOWED = {
    SESSIONS, FINALS, "AGENTS.md", "CLAUDE.md", "notes.md", "backlog.md",
    "const.md", "reports", "README.md", "__pycache__", DELETION_LOG,
}
SCRIPT_EXT = {".py", ".ps1", ".lsp", ".scr", ".cs", ".bat", ".sh", ".js", ".log", ".txt"}
# Letters that NFKD does not reduce to ASCII on its own.
TRANSLIT = str.maketrans("ıİøØłŁđĐßæÆœŒ", "iIoOlLdDsaAoO")
CURRENT_HEADER = "| Type | Current | Date | Note |\n| --- | --- | --- | --- |\n"


def ascii_name(text):
    text = unicodedata.normalize("NFKD", text.translate(TRANSLIT)).encode("ascii", "ignore").decode()
    text = re.sub(r"[^A-Za-z0-9]+", "_", text).strip("_")
    return "_".join(p[:1].upper() + p[1:] for p in text.split("_") if p)


def allowed_in_root(name):
    return name in ROOT_ALLOWED or name.startswith(".") or name.startswith("_Move_Log")


def loose(project):
    return sorted(p for p in project.iterdir() if not allowed_in_root(p.name))


def latest_session(project):
    folder = project / SESSIONS
    if not folder.is_dir():
        return None
    sessions = sorted(p for p in folder.iterdir() if p.is_dir())
    return sessions[-1] if sessions else None


def read_current(project):
    """Reads the CURRENT.md table as {type: [type, file, date, note]}."""
    path = project / FINALS / "CURRENT.md"
    rows = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            cells = [x.strip() for x in line.strip().strip("|").split("|")]
            if len(cells) >= 4 and cells[0] not in ("Type", "") and not set(cells[0]) <= {"-"}:
                rows[cells[0]] = cells[:4]
    return path, rows


def write_current(project, type_, file, date, note):
    path, rows = read_current(project)
    rows[type_] = [type_, "`%s`" % file, date, note or ""]
    table = CURRENT_HEADER + "".join("| %s |\n" % " | ".join(v) for _, v in sorted(rows.items()))
    if path.is_file():
        text = path.read_text(encoding="utf-8")
        m = re.search(r"\| Type \|.*?(?=\n(?!\|)|\Z)", text, re.S)
        text = text[:m.start()] + table.rstrip("\n") + text[m.end():] if m else text.rstrip() + "\n\n" + table
    else:
        text = ("# Finals · current versions\n\nThe latest final of each type. This table is updated by "
                "the `project-files` skill's script.\n\n" + table)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path


def next_version(folder):
    numbers = [int(m.group(1)) for p in folder.glob("v*_*") if (m := re.match(r"v(\d+)_", p.name))]
    return max(numbers, default=0) + 1


def cmd_status(project, a):
    print("Project:", project)
    items = loose(project)
    print("Loose in root: %d" % len(items))
    for p in items[:40]:
        print("  ", p.name + ("/" if p.is_dir() else ""))
    latest = latest_session(project)
    print("Latest session:", latest.relative_to(project) if latest else "none")
    _, rows = read_current(project)
    print("Current finals:" if rows else "No finals yet")
    for v in rows.values():
        print("   %s: %s  %s" % (v[0], v[1], v[3]))
    return 0


def cmd_open(project, a):
    name = "%s_%s" % (dt.datetime.now().strftime("%Y-%m-%d_%H%M"), ascii_name(a.task))
    target = project / SESSIONS / name
    target.mkdir(parents=True, exist_ok=False)
    (project / FINALS).mkdir(exist_ok=True)
    print("opened ", target.relative_to(project))
    _, rows = read_current(project)
    for v in rows.values():
        print("start from  %s: %s" % (v[0], v[1]))
    return 0


def cmd_final(project, a):
    source = Path(a.file)
    source = source if source.is_absolute() else (project / source)
    if not source.is_file():
        print("STOPPED: file not found:", source, file=sys.stderr)
        return 2
    type_ = ascii_name(a.type)
    folder = project / FINALS / type_
    folder.mkdir(parents=True, exist_ok=True)
    today = dt.date.today().isoformat()
    target = folder / ("v%02d_%s_%s" % (next_version(folder), today, source.name))
    if target.exists():
        print("STOPPED: target already exists:", target, file=sys.stderr)
        return 2
    (shutil.copy2 if a.copy else shutil.move)(str(source), str(target))
    relative = target.relative_to(project / FINALS).as_posix()
    write_current(project, type_, relative, today, a.note)
    print("%s  %s -> %s" % ("copied" if a.copy else "moved", source.name, target.relative_to(project)))
    print("CURRENT.md updated:", type_)
    return 0


def cmd_sweep(project, a):
    target = Path(a.session) if a.session else latest_session(project)
    if target and not target.is_absolute():
        target = project / target
    if not target or not target.is_dir():
        print("STOPPED: no session folder. Run `open` first or pass --session.", file=sys.stderr)
        return 2
    items = loose(project)
    if not items:
        print("Root is clean.")
        return 0
    for p in items:
        sub = target / ("Scripts" if p.is_file() and p.suffix.lower() in SCRIPT_EXT else "")
        new = sub / p.name
        if new.exists():
            print("skipped  %s (already in target)" % p.name)
            continue
        if a.apply:
            sub.mkdir(parents=True, exist_ok=True)
            shutil.move(str(p), str(new))
        print("%s  %s -> %s" % ("moved" if a.apply else "would move", p.name, new.relative_to(project)))
    if not a.apply:
        print("Dry run. Add --apply to move.")
    return 0


def size_text(n):
    for unit in ("B", "KB", "MB"):
        if n < 1024:
            return ("%d %s" if unit == "B" else "%.1f %s") % (n, unit)
        n /= 1024
    return "%.1f GB" % n


def session_date(folder):
    m = re.match(r"(\d{4}-\d{2}-\d{2})", folder.name)
    try:
        return dt.date.fromisoformat(m.group(1)) if m else None
    except ValueError:
        return None


def old_sessions(project, days):
    """Session folders that have a newer session after them and whose name date and latest
    file change are both older than `days`: (folder, file count, bytes)."""
    folder = project / SESSIONS
    if not folder.is_dir():
        return []
    sessions = sorted(p for p in folder.iterdir() if p.is_dir() and session_date(p))
    cutoff = dt.datetime.now() - dt.timedelta(days=days)
    result = []
    for s in sessions[:-1]:  # the newest session always stays
        files = [p for p in s.rglob("*") if p.is_file()]
        opened = dt.datetime.combine(session_date(s), dt.time())
        last = max((dt.datetime.fromtimestamp(p.stat().st_mtime) for p in files), default=opened)
        if opened < cutoff and last < cutoff:
            result.append((s, len(files), sum(p.stat().st_size for p in files)))
    return result


def send_to_recycle_bin(folder):
    """Sends a folder to the Windows Recycle Bin. Returns None on success, else an error text."""
    command = ("Add-Type -AssemblyName Microsoft.VisualBasic; "
               "[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory($env:TO_DELETE, "
               "'OnlyErrorDialogs', 'SendToRecycleBin')")
    r = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
                       env={**os.environ, "TO_DELETE": str(folder)}, capture_output=True, text=True)
    if r.returncode != 0 or folder.exists():
        return (r.stderr or "folder is still there").strip()[-300:]
    return None


def cmd_clean(project, a):
    if a.apply and not a.permanent and os.name != "nt":
        print("STOPPED: the Recycle Bin is only supported on Windows. Add --permanent to delete outright.",
              file=sys.stderr)
        return 2
    candidates = old_sessions(project, a.days)
    if not candidates:
        print("Nothing to delete (no session older than %d days with a newer one after it)." % a.days)
        return 0
    method = "permanent" if a.permanent else "Recycle Bin"
    total, log = 0, project / DELETION_LOG
    for s, count, size in candidates:
        if not a.apply:
            print("would delete  %s  (%d files, %s)" % (s.name, count, size_text(size)))
            total += size
            continue
        # On Windows a rename fails while any file inside is open in another program.
        temp = s.with_name(s.name + ".deleting")
        try:
            s.rename(temp)
        except OSError:
            print("skipped  %s (a file inside is open; close the program and try again)" % s.name)
            continue
        temp.rename(s)  # keep the real name in the Recycle Bin
        if a.permanent:
            try:
                shutil.rmtree(s)
                error = None
            except OSError as e:
                error = str(e)
        else:
            error = send_to_recycle_bin(s)
        if error:
            print("STOPPED  %s: could not delete (%s). Check what is left." % (s.name, error), file=sys.stderr)
            return 2
        new = not log.exists()
        with open(log, "a", newline="", encoding="utf-8-sig") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["date", "session", "files", "bytes", "method"])
            w.writerow([dt.datetime.now().isoformat(timespec="seconds"), s.name, count, size, method])
        total += size
        print("deleted  %s  (%s, %s)" % (s.name, size_text(size), method))
    if a.apply:
        print("Deleted %s in total (%s). Log: %s" % (size_text(total), method, DELETION_LOG))
        if not a.permanent:
            print("Disk space is freed once the Recycle Bin is emptied.")
    else:
        print("Total %s. Method: %s. Dry run. Add --apply to delete." % (size_text(total), method))
    return 0


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--project", default=".", help="Project root (default: current folder)")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("status")
    x = sub.add_parser("open"); x.add_argument("--task", required=True)
    x = sub.add_parser("final")
    x.add_argument("--file", required=True); x.add_argument("--type", required=True)
    x.add_argument("--note"); x.add_argument("--copy", action="store_true")
    x = sub.add_parser("sweep"); x.add_argument("--session"); x.add_argument("--apply", action="store_true")
    x = sub.add_parser("clean")
    x.add_argument("--days", type=int, default=30); x.add_argument("--apply", action="store_true")
    x.add_argument("--permanent", action="store_true")
    a = p.parse_args()
    project = Path(a.project).expanduser().resolve()
    return {"status": cmd_status, "open": cmd_open, "final": cmd_final, "sweep": cmd_sweep,
            "clean": cmd_clean}[a.command](project, a)


if __name__ == "__main__":
    sys.exit(main())
