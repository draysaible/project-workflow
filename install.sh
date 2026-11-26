#!/usr/bin/env sh
# Installs the project-workflow skills for Claude Code and Codex in one go.
#
#   ./install.sh                 install (skips skills that are already there)
#   ./install.sh --update        replace installed copies with this version
#   ./install.sh --only claude   install for one agent only (claude | codex)
#
# Skills are copied to:
#   Claude Code  ~/.claude/skills/
#   Codex        ~/.agents/skills/
set -eu

update=0
only=all
root="${INSTALL_ROOT:-$HOME}"
while [ $# -gt 0 ]; do
  case "$1" in
    --update) update=1 ;;
    --only) shift; only="${1:-}" ;;
    *) echo "unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
case "$only" in all|claude|codex) ;; *) echo "--only must be claude or codex" >&2; exit 2 ;; esac

here="$(cd "$(dirname "$0")" && pwd)"
install_for() {
  agent="$1"; dir="$2"
  mkdir -p "$dir"
  for skill in new-project project-files; do
    dest="$dir/$skill"
    if [ -e "$dest" ]; then
      if [ "$update" -eq 0 ]; then
        echo "skipped   $agent  $skill (already installed; run with --update to replace)"
        continue
      fi
      rm -rf "$dest"; verb="updated  "
    else
      verb="installed"
    fi
    cp -R "$here/skills/$skill" "$dest"
    find "$dest" -name __pycache__ -type d -prune -exec rm -rf {} +
    echo "$verb $agent  $skill -> $dest"
  done
}

[ "$only" = codex ] || install_for "Claude Code" "$root/.claude/skills"
[ "$only" = claude ] || install_for "Codex" "$root/.agents/skills"

command -v python3 >/dev/null 2>&1 || echo "Note: python3 was not found. The skills' scripts need it."
echo "Done. Start a new Claude Code or Codex session to use the skills."
