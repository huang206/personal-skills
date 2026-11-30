#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET_DIR="${TARGET_DIR:-${HOME}/.agents/skills}"
DRY_RUN=0
UNLINK=0
PRUNE_DUPES=0

usage() {
  cat <<'EOF'
Usage: ./install.sh [options]

Symlink all portable skills (<repo>/<skill>/SKILL.md) into ~/.agents/skills/,
which is natively discovered by opencode, agy, ZCode, Claude Code, and Codex.

Options:
  --target DIR     Override target directory (default: ~/.agents/skills)
  --prune-dupes    Remove duplicate symlinks in ~/.config/opencode/skills and
                   ~/.gemini/config/skills that point to this repo or opencode-config
  --unlink         Remove symlinks in TARGET_DIR that point into this repo
  --dry-run        Print planned actions without modifying the filesystem
  -h, --help       Show this help message
EOF
}

while [ "$#" -gt 0 ]; do
  case "$1" in
    --target)
      [ "$#" -ge 2 ] || { echo "error: --target requires a directory" >&2; exit 2; }
      TARGET_DIR="$2"
      shift 2
      ;;
    --dry-run)
      DRY_RUN=1
      shift
      ;;
    --unlink)
      UNLINK=1
      shift
      ;;
    --prune-dupes)
      PRUNE_DUPES=1
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      echo "error: unknown option: $1" >&2
      usage >&2
      exit 2
      ;;
  esac
done

run_cmd() {
  if [ "$DRY_RUN" -eq 1 ]; then
    printf '[dry-run] %s\n' "$*"
  else
    "$@"
  fi
}

link_entry() {
  local src="$1"
  local dst="$2"

  if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$src" ]; then
    echo "ok: $dst -> $src"
    return 0
  fi

  if [ -e "$dst" ] || [ -L "$dst" ]; then
    local backup="${dst}.bak.$(date +%Y%m%d%H%M%S)"
    run_cmd mv "$dst" "$backup"
    echo "backup: $dst -> $backup"
  fi

  run_cmd ln -s "$src" "$dst"
  echo "linked: $dst -> $src"
}

check_duplicate() {
  local skill_name="$1"
  local dup_dir
  for dup_dir in "${HOME}/.config/opencode/skills" "${HOME}/.gemini/config/skills"; do
    local dup="${dup_dir}/${skill_name}"
    if [ -L "$dup" ]; then
      local target
      target="$(readlink "$dup" || true)"
      if [ "$PRUNE_DUPES" -eq 1 ]; then
        run_cmd rm "$dup"
        echo "pruned duplicate symlink: $dup -> $target"
      else
        echo "warn: duplicate skill entry exists at $dup (-> $target); re-run with --prune-dupes or remove it" >&2
      fi
    elif [ -e "$dup" ]; then
      echo "warn: duplicate directory exists at $dup alongside ${TARGET_DIR}/${skill_name}" >&2
    fi
  done
}

if [ "$UNLINK" -eq 0 ]; then
  run_cmd mkdir -p "$TARGET_DIR"
fi

count=0
for skill_md in "${REPO_DIR}"/*/SKILL.md; do
  [ -f "$skill_md" ] || continue
  skill_dir="$(dirname "$skill_md")"
  skill_name="$(basename "$skill_dir")"
  dst="${TARGET_DIR}/${skill_name}"

  if [ "$UNLINK" -eq 1 ]; then
    if [ -L "$dst" ] && [ "$(readlink "$dst")" = "$skill_dir" ]; then
      run_cmd rm "$dst"
      echo "unlinked: $dst"
      count=$((count + 1))
    fi
  else
    link_entry "$skill_dir" "$dst"
    check_duplicate "$skill_name"
    count=$((count + 1))
  fi
done

echo "done: processed $count skill(s) in $TARGET_DIR"
