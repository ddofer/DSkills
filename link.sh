#!/usr/bin/env bash
# Link skills from this repo into ~/.claude/skills and ~/.agents/skills.
# Usage:
#   ./link.sh                         # link all skills (skills/ and experimental/)
#   ./link.sh --pack craft thinking   # link one or more packs: craft, thinking, research, codex, all
#   ./link.sh writing-for-readers ... # link named skills
#   ./link.sh --uninstall             # remove symlinks pointing into this repo
# Safe to rerun. Never replaces a non-symlink folder; prunes broken symlinks into this repo.
set -eu

repo="$(cd -- "$(dirname "$0")" >/dev/null && pwd)"
src="$repo/skills"
exp="$repo/experimental"
dests=("$HOME/.claude/skills" "$HOME/.agents/skills")
selected=()

skill_dir() {
  if [ -d "$src/$1" ]; then
    printf '%s\n' "$src/$1"
  elif [ -d "$exp/$1" ]; then
    printf '%s\n' "$exp/$1"
  fi
}

pack_skills() {
  case "$1" in
    craft)    selected+=(writing-for-readers deslop visual-deslop tufte-data-viz) ;;
    thinking) selected+=(sit idea-audit) ;;
    research) selected+=(academic-rebuttal skim-review paper-reality-check review-final-pass results-page) ;;
    codex)    selected+=(codex-workers council hybrid) ;;
    all)
      for d in "$src"/*/ "$exp"/*/; do
        [ -d "$d" ] || continue
        selected+=("$(basename "$d")")
      done
      ;;
    *)        echo "unknown pack: $1 (expected craft, thinking, research, codex, all)" >&2; exit 1 ;;
  esac
}

prune_stale() {
  for dest in "${dests[@]}"; do
    [ -d "$dest" ] || continue
    for entry in "$dest"/*; do
      [ -L "$entry" ] || continue
      target="$(readlink "$entry" || true)"
      case "$target" in
        "$src"/*|"$exp"/*)
          if [ ! -e "$entry" ]; then
            rm -f "$entry"
            echo "pruned stale $entry"
          fi
          ;;
      esac
    done
  done
}

uninstall_all() {
  for dest in "${dests[@]}"; do
    [ -d "$dest" ] || continue
    for entry in "$dest"/*; do
      [ -L "$entry" ] || continue
      target="$(readlink "$entry" || true)"
      case "$target" in
        "$src"/*|"$exp"/*)
          rm -f "$entry"
          echo "removed $entry"
          ;;
      esac
    done
  done
}

mode="link"
while [ $# -gt 0 ]; do
  case "$1" in
    --uninstall)
      mode="uninstall"
      shift
      ;;
    --pack)
      shift
      [ $# -gt 0 ] && [ "${1#-}" = "$1" ] || { echo "--pack needs a pack name" >&2; exit 1; }
      while [ $# -gt 0 ] && [ "${1#-}" = "$1" ]; do
        pack_skills "$1"
        shift
      done
      ;;
    -h|--help)
      sed -n '2,8p' "$0"
      exit 0
      ;;
    -*)
      echo "unknown option: $1" >&2
      sed -n '3,7p' "$0" >&2
      exit 1
      ;;
    *)
      selected+=("$1")
      shift
      ;;
  esac
done

if [ "$mode" = "uninstall" ]; then
  uninstall_all
  exit 0
fi

if [ ${#selected[@]} -eq 0 ]; then
  pack_skills all
fi

prune_stale

needs_codex_workers=0
has_codex_workers=0
for name in "${selected[@]}"; do
  case "$name" in council|hybrid) needs_codex_workers=1 ;; esac
  [ "$name" = "codex-workers" ] && has_codex_workers=1
done
if [ "$needs_codex_workers" -eq 1 ] && [ "$has_codex_workers" -eq 0 ] && [ ! -e "$HOME/.claude/skills/codex-workers" ]; then
  echo "note: council and hybrid reference codex-workers; link it too with ./link.sh codex-workers (or ./link.sh --pack codex)" >&2
fi

for dest in "${dests[@]}"; do
  mkdir -p "$dest"
  for name in "${selected[@]}"; do
    skill="$(skill_dir "$name")"
    if [ -z "$skill" ]; then
      echo "skip $name: not found under $src or $exp" >&2
      continue
    fi
    case "$dest:$name" in */.agents/skills:codex-workers|*/.agents/skills:council|*/.agents/skills:hybrid) continue ;; esac
    if [ -e "$dest/$name" ] && [ ! -L "$dest/$name" ]; then
      echo "skip $dest/$name: a real folder is there" >&2
      continue
    fi
    ln -sfn "$skill" "$dest/$name"
    echo "linked $dest/$name"
  done
done
