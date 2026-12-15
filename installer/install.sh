#!/usr/bin/env bash
set -euo pipefail

# Garura Installer
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/intent-driven-ai/garura/main/installer/install.sh | bash
#   curl -fsSL https://raw.githubusercontent.com/intent-driven-ai/garura/main/installer/install.sh | bash -s -- --project-name my-app
#   curl -fsSL https://raw.githubusercontent.com/intent-driven-ai/garura/main/installer/install.sh | bash -s -- --version v3.0.0
#   curl -fsSL https://raw.githubusercontent.com/intent-driven-ai/garura/main/installer/install.sh | bash -s -- --version main
#
# --version <tag>   install a published release, e.g. v3.0.0
# --version main    install the newest work on main (unreleased)
# (no --version)    install the latest published release

REPO="intent-driven-ai/garura"
# Skills that must not be deployed into target projects (space-separated).
# Deployment is handled by the sudarshan /sud:install meta-play.
EXCLUDED_SKILLS=""

# --- Helpers ---

info()  { printf '\033[1;34m[garura]\033[0m %s\n' "$1"; }
ok()    { printf '\033[1;32m[garura]\033[0m %s\n' "$1"; }
warn()  { printf '\033[1;33m[garura]\033[0m %s\n' "$1"; }
err()   { printf '\033[1;31m[garura]\033[0m %s\n' "$1" >&2; }

cleanup() {
  if [ -n "${TMPDIR_WORK:-}" ] && [ -d "$TMPDIR_WORK" ]; then
    rm -rf "$TMPDIR_WORK"
  fi
}
trap cleanup EXIT

# --- Parse arguments ---

PROJECT_NAME=""
VERSION=""
TARGET_DIR="$(pwd)"

while [ $# -gt 0 ]; do
  case "$1" in
    --project-name)
      shift
      PROJECT_NAME="${1:-}"
      if [ -z "$PROJECT_NAME" ]; then
        err "--project-name requires a value"
        exit 1
      fi
      ;;
    --version)
      shift
      VERSION="${1:-}"
      if [ -z "$VERSION" ]; then
        err "--version requires a value (a release tag such as v3.0.0, or main)"
        exit 1
      fi
      ;;
    *)
      err "Unknown option: $1"
      exit 1
      ;;
  esac
  shift
done

if [ -z "$PROJECT_NAME" ]; then
  PROJECT_NAME="$(basename "$TARGET_DIR")"
fi

# --- Detect mode ---

GARURA_CONFIG="$TARGET_DIR/.garura/core/config.yaml"
VERSION_FILE="$TARGET_DIR/.garura/core/garura-version"
MODE="init"
if [ -f "$GARURA_CONFIG" ]; then
  MODE="upgrade"
fi

# --- Resolve the version to install ---

if [ -z "$VERSION" ]; then
  info "Finding the latest Garura release..."
  VERSION="$(curl -fsSL "https://api.github.com/repos/$REPO/releases/latest" 2>/dev/null \
    | python3 -c 'import json,sys; print(json.load(sys.stdin)["tag_name"])' 2>/dev/null || true)"
  if [ -z "$VERSION" ]; then
    err "Could not find the latest Garura release on GitHub."
    err "Try again, or name a version: --version v3.0.0 (or --version main for unreleased work)."
    exit 1
  fi
fi

if [ "$VERSION" = "main" ]; then
  ARCHIVE_URL="https://github.com/$REPO/archive/refs/heads/main.tar.gz"
  MAIN_SHA="$(curl -fsSL "https://api.github.com/repos/$REPO/commits/main" 2>/dev/null \
    | python3 -c 'import json,sys; print(json.load(sys.stdin)["sha"][:8])' 2>/dev/null || true)"
  INSTALLED_VERSION="main${MAIN_SHA:+@$MAIN_SHA}"
else
  ARCHIVE_URL="https://github.com/$REPO/archive/refs/tags/$VERSION.tar.gz"
  INSTALLED_VERSION="$VERSION"
fi

# --- Download repo archive ---

info "Downloading Garura $INSTALLED_VERSION from GitHub..."
TMPDIR_WORK="$(mktemp -d)"

if ! curl -fsSL "$ARCHIVE_URL" -o "$TMPDIR_WORK/garura.tar.gz"; then
  err "Garura version '$VERSION' was not found."
  err "See the published releases: https://github.com/$REPO/releases"
  exit 1
fi
tar xzf "$TMPDIR_WORK/garura.tar.gz" -C "$TMPDIR_WORK"

# The archive holds one top-level folder (garura-main, garura-3.0.0, ...)
SRC_DIR="$(find "$TMPDIR_WORK" -mindepth 1 -maxdepth 1 -type d | head -1)"
# The config's source is core/config.yaml (ADR 040); a release made before it keeps it at
# .garura/core/config.yaml.
SRC_CONFIG="$SRC_DIR/core/config.yaml"
[ -f "$SRC_CONFIG" ] || SRC_CONFIG="$SRC_DIR/.garura/core/config.yaml"

if [ -z "$SRC_DIR" ] || [ ! -d "$SRC_DIR/core" ]; then
  err "Downloaded archive does not contain core/ directory. Something went wrong."
  exit 1
fi

COMPONENTS_DIR="$SRC_DIR/core/components"

# --- Utility functions ---

copy_dir() {
  local src="$1" dest="$2"
  mkdir -p "$dest"
  cp -R "$src"/* "$dest"/ 2>/dev/null || true
}

# --- What the person had already ---
# A path that exists and that no earlier Garura manifest lists is the person's. It is kept beside as
# <name>.before-garura, and uninstall-garura puts it back, by the same script the install-garura tool uses.
# A release without the script has no manifest either: a first install of it keeps the path the same way, and an
# upgrade of it replaces its own parts as before.

LAID=()

make_room() {
  local rel="$1" persons="$COMPONENTS_DIR/plays/install-garura/scripts/persons_files.py" laid
  for laid in ${LAID[@]+"${LAID[@]}"}; do
    if [ "$laid" = "$rel" ]; then return 0; fi
  done
  LAID+=("$rel")
  if [ ! -e "$TARGET_DIR/$rel" ] && [ ! -L "$TARGET_DIR/$rel" ]; then
    return 0
  fi
  if [ -f "$persons" ]; then
    python3 "$persons" aside --target "$TARGET_DIR" --path "$rel"
  elif [ "$MODE" = "init" ] && [ ! -e "$TARGET_DIR/$rel.before-garura" ]; then
    mv "$TARGET_DIR/$rel" "$TARGET_DIR/$rel.before-garura"
    warn "  KEPT YOURS: $rel was there already. It is now $rel.before-garura."
  fi
}

# The manifest of the install: what uninstall-garura takes away and puts back, and what the next install knows
# for its own.
write_manifest() {
  local persons="$COMPONENTS_DIR/plays/install-garura/scripts/persons_files.py"
  [ -f "$persons" ] || return 0
  python3 "$persons" record --target "$TARGET_DIR" --components ${LAID[@]+"${LAID[@]}"} \
    --context "~/.garura/core/context" --files .garura/core/garura-version ${SURFACE:+--surface "$SURFACE"}
}

# --- Transform config.yaml ---

transform_config() {
  local content="$1" name="$2"
  local scripts="$COMPONENTS_DIR/plays/install-garura/scripts"
  # install.py's own transform: the code host comes from the project's git remote, or is local.
  # A release made before it names the host that way falls through to the lines below.
  if grep -q "^def detect_remote" "$scripts/install.py" 2>/dev/null; then
    printf '%s\n' "$content" | python3 -c '
import sys
sys.path.insert(0, sys.argv[1])
import install
sys.stdout.write(install.transform_config(sys.stdin.read(), sys.argv[2], "claude", install.detect_remote(sys.argv[3])))
' "$scripts" "$name" "$TARGET_DIR" 2>/dev/null && return
  fi
  # (an older release calls the context folder `memory` in its config)
  echo "$content" \
    | sed -E "s/^([[:space:]]*name:[[:space:]]*).+$/\1$name/" \
    | sed -E "s/^([[:space:]]*type:[[:space:]]*).+$/\1Project/" \
    | sed -E "s|^([[:space:]]*skills:[[:space:]]*).+$|\1./.claude/skills/|" \
    | sed -E "s|^([[:space:]]*commands:[[:space:]]*).+$|\1./.claude/skills/|" \
    | sed -E "s|^([[:space:]]*agents:[[:space:]]*).+$|\1./.claude/agents/|" \
    | sed -E "s|^([[:space:]]*context:[[:space:]]*).+$|\1~/.garura/core/context/|" \
    | sed -E "s|^([[:space:]]*memory:[[:space:]]*).+$|\1~/.garura/core/context/|" \
    | sed -E '/^platform:/d' \
    | sed -E 's/^(  platform:[[:space:]]*).+$/\1local/' \
    | sed -E '/^github:/,/^[^ ]/{ /^github:/d; /^  /d; }' \
    | sed -E '/^$/N;/^\n$/d'
}

# --- The settings of an existing config, and the writer's model ---
# An upgrade never changes what a person set: it adds each setting the config lacks, with its comment
# and its default, and makes models.think the model of the three commands that work on it, by the same
# script the install-garura tool uses. A release without the script installs as before.

update_config() {
  local script="$COMPONENTS_DIR/plays/install-garura/scripts/config_system.py"
  [ -f "$script" ] && [ -f "$TARGET_DIR/.garura/core/config.yaml" ] || return 0
  python3 "$script" --target "$TARGET_DIR" --source "$SRC_CONFIG" "$@" || warn "  Could not bring the config up to date."
}

# --- The project's instructions ---
# The text is the project's own instructions, project-instructions.md, as install.py lays them, never Garura's
# development guide. A CLAUDE.md the project has is never changed: Garura's goes beside it as CLAUDE.md.new.
# A release made before that file falls back to its CLAUDE.md with the parts about Garura's source taken out.
# (Only the Codex adapter writes an AGENTS.md, by the same rule.)

write_claude_md() {
  local own="$COMPONENTS_DIR/plays/install-garura/project-instructions.md"
  SURFACE="CLAUDE.md"
  if [ -e "$TARGET_DIR/CLAUDE.md" ] || [ -L "$TARGET_DIR/CLAUDE.md" ] || [ "$MODE" = "upgrade" ]; then
    SURFACE="CLAUDE.md.new"
  fi
  if [ -f "$own" ]; then
    python3 -c '
import re, sys
with open(sys.argv[1], encoding="utf-8") as fh:
    text = fh.read()
title = "# CLAUDE.md \u2014 " + sys.argv[2]
text = re.sub(r"(?m)^# .*$", lambda m: title, text, count=1) if re.search(r"(?m)^# .*$", text) else title + "\n\n" + text
with open(sys.argv[3], "w", encoding="utf-8") as fh:
    fh.write(text)
' "$own" "$PROJECT_NAME" "$TARGET_DIR/$SURFACE"
  elif [ -f "$SRC_DIR/CLAUDE.md" ]; then
    transform_claude_md "$(cat "$SRC_DIR/CLAUDE.md")" "$PROJECT_NAME" > "$TARGET_DIR/$SURFACE"
  else
    SURFACE=""
    return 0
  fi
  if [ "$SURFACE" = "CLAUDE.md.new" ]; then
    info "  Wrote CLAUDE.md.new: your CLAUDE.md is kept as it is. Review and merge them by hand."
  else
    info "  Wrote CLAUDE.md"
  fi
}

# --- Transform CLAUDE.md ---

transform_claude_md() {
  local content="$1" name="$2"

  # Use a temp file for multi-step sed transforms
  local tmpfile
  tmpfile="$(mktemp)"
  echo "$content" > "$tmpfile"

  # Update title
  sed -i.bak -E "s/^# CLAUDE\.md$/# CLAUDE.md — $name/" "$tmpfile"

  # Replace architecture diagram block
  python3 -c "
import re, sys
with open('$tmpfile', 'r') as f:
    text = f.read()

new_diagram = '''\`\`\`
.claude/                   # AI components (managed by Garura)
\u251c\u2500\u2500 agents/               # Agent definitions
\u2514\u2500\u2500 skills/               # Commands + skills

.garura/
\u251c\u2500\u2500 core/
\u2502   \u251c\u2500\u2500 context/          # Project context: practices, templates, standards
\u2502   \u2514\u2500\u2500 config.yaml       # Project configuration
\u2514\u2500\u2500 project/              # Short-term context: checkpoints, specs
    \u2514\u2500\u2500 specs/
\`\`\`'''

text = re.sub(r'\`\`\`\ncore/components/.*?\`\`\`', new_diagram, text, flags=re.DOTALL)

# Remove Source of Truth section
text = re.sub(r'### 1\. Source of Truth[\s\S]*?(?=### 2\. Execution Model)', '', text)

# Remove deploy-command reference (deployment handled by /sud:install)
text = re.sub(r'After editing source, run \`/sud:install\`\.\n*', '', text)

# Update config path references
text = text.replace('\`.garura/core/config.yaml\`', '\`.garura/core/config.yaml\`')

# Remove doc references
text = re.sub(r'- \`docs/.*\n', '', text)

# Collapse multiple blank lines
text = re.sub(r'\n{3,}', '\n\n', text)

with open('$tmpfile', 'w') as f:
    f.write(text)
" 2>/dev/null

  cat "$tmpfile"
  rm -f "$tmpfile" "$tmpfile.bak"
}

# --- The context system (ADR 035 §8, ADR 076) ---
# The context tool, its settings, the project's context folder, short-term context's folder and
# the context guide every agent reads, laid by the same script the install-garura tool uses;
# then a check that the tool runs and reaches the project's tiers. The install brings no
# context: the tool downloads Phoenix context the first time it needs it. A release without the
# script installs as before. An upgrade removes the memory tool and the memory guide an install before
# ADR 076 laid, because the tool and its guide are now named context.

install_context_system() {
  local script="$COMPONENTS_DIR/plays/install-garura/scripts/context_system.py"
  if [ ! -f "$script" ]; then
    warn "  This release has no context system; skipped."
    return 0
  fi
  info "  Installing the context system..."
  local version=()  # the pages laid on this machine carry the installed version, where the release can say it
  if grep -q -- "--shipped-version" "$script"; then version=(--shipped-version "$INSTALLED_VERSION"); fi
  python3 "$script" --target "$TARGET_DIR" --tool claude --source "$SRC_DIR" ${version[@]+"${version[@]}"} || CONTEXT_CHECK_FAILED=1
  if [ "$MODE" = "upgrade" ]; then
    rm -f "$TARGET_DIR/.claude/rules/garura-memory.md"
    rm -rf "$TARGET_DIR/.garura/core/tools/memory"
  fi
}

# --- The layout (#1119) ---
# Everything Garura writes sits under .garura/. Work an earlier release wrote at the project's root (product/,
# design/, CONSTRAINTS.md, docs/adr/, tasks/) or in an issue's old folders (runs/, status/, briefs/, eval/) moves
# into the layout, with git mv in a git repository and a plain move otherwise; nothing is deleted, a place whose
# new place is there already stays, and the lines say what moved and what stayed. A release without the script
# moves nothing.

move_layout() {
  local script="$COMPONENTS_DIR/plays/install-garura/scripts/layout_move.py"
  if [ ! -f "$script" ]; then
    return 0
  fi
  python3 "$script" --target "$TARGET_DIR" | sed '$d' || warn "  Could not move the earlier work into .garura/."
}

# --- The tools (#860) ---
# Commands and skills run Garura's tools after the install, so every tool goes to
# .garura/core/tools/<name>/, laid by the same script the install-garura tool uses.
# The context tool is laid by the context system above. A release without the script installs
# as before.

install_tools() {
  local script="$COMPONENTS_DIR/plays/install-garura/scripts/tools_system.py"
  if [ ! -f "$script" ]; then
    return 0
  fi
  info "  Installing the tools..."
  python3 "$script" --target "$TARGET_DIR" --source "$SRC_DIR" > /dev/null
}

# --- The ignore file (#1084) ---
# .garura/.gitignore keeps the run's own files out of git (status markers, caches and each command's
# working folder under an issue's context/), so the next command that wants a clean tree does not
# stop on them. It is written by the same script the install-garura tool uses, so the two never
# differ; an upgrade writes it again to keep it current. A release without the list installs as before.

install_gitignore() {
  local scripts="$COMPONENTS_DIR/plays/install-garura/scripts"
  if ! grep -q "^STATUS_GITIGNORE" "$scripts/install.py" 2>/dev/null; then
    return 0
  fi
  mkdir -p "$TARGET_DIR/.garura"
  python3 -c '
import sys
sys.path.insert(0, sys.argv[1])
import install
with open(sys.argv[2], "w", encoding="utf-8") as fh:
    fh.write(install.STATUS_GITIGNORE)
' "$scripts" "$TARGET_DIR/.garura/.gitignore" || warn "  Could not write .garura/.gitignore."
}

# Called after the version is recorded, as install.py writes its manifest first: a failed
# check leaves an install the next run can see and lay again.
stop_if_context_check_failed() {
  if [ -n "${CONTEXT_CHECK_FAILED:-}" ]; then
    err "Installed, but the context check failed (see above). The project's agents cannot use context until it is fixed."
    exit 1
  fi
}

# --- Deploy skills (honoring EXCLUDED_SKILLS) ---

# A part is skipped when its front matter says `deprecated: true` or `stale: true` (yes/1/on
# too). A folder is read through its SKILL.md; an agent is read as its own file.
# Exit 0 when the part is skipped, else exit 1.
is_skipped_part() {
  local part="${1%/}" md
  if [ -d "$part" ]; then
    md="$part/SKILL.md"
  else
    md="$part"
  fi
  [ -f "$md" ] || return 1
  awk '
    NR == 1 { if ($0 != "---") exit 1; next }
    $0 == "---" { exit 1 }
    /^(deprecated|stale):[[:space:]]*/ {
      v = $0; sub(/^[a-z]+:[[:space:]]*/, "", v); sub(/[[:space:]]*(#.*)?$/, "", v)
      gsub(/["\047]/, "", v); v = tolower(v)
      if (v == "true" || v == "yes" || v == "1" || v == "on") { found = 1; exit 0 }
    }
    END { exit found ? 0 : 1 }
  ' "$md"
}

deploy_agents() {
  local src="$1" dest="$2"
  mkdir -p "$dest"
  for agent_file in "$src"/*.md; do
    [ -f "$agent_file" ] || continue
    if is_skipped_part "$agent_file"; then
      continue
    fi
    make_room ".claude/agents/$(basename "$agent_file")"
    cp "$agent_file" "$dest/"
  done
}

deploy_skills() {
  local src="$1" dest="$2"
  mkdir -p "$dest"
  for skill_dir in "$src"/*/; do
    local skill_name
    skill_name="$(basename "$skill_dir")"
    # Skip excluded skills
    if echo "$EXCLUDED_SKILLS" | grep -qw "$skill_name"; then
      continue
    fi
    if is_skipped_part "$skill_dir"; then
      continue
    fi
    make_room ".claude/skills/$skill_name"
    copy_dir "$skill_dir" "$dest/$skill_name"
  done
}

# ===================================================================
# INIT MODE — Fresh installation
# ===================================================================

if [ "$MODE" = "init" ]; then
  info "Initializing Garura $INSTALLED_VERSION in $TARGET_DIR..."
  info "  Project name: $PROJECT_NAME"

  # 1. Deploy agents
  if [ -d "$COMPONENTS_DIR/agents" ]; then
    info "  Deploying agents..."
    deploy_agents "$COMPONENTS_DIR/agents" "$TARGET_DIR/.claude/agents"
  fi

  # 2. Deploy skills (honoring EXCLUDED_SKILLS)
  if [ -d "$COMPONENTS_DIR/skills" ]; then
    info "  Deploying skills..."
    deploy_skills "$COMPONENTS_DIR/skills" "$TARGET_DIR/.claude/skills"
  fi

  # 3. Deploy commands → .claude/skills/ (a command installs like a skill; the plays folder
  #    holds only the admin tools install-garura and uninstall-garura and is never installed)
  if [ -d "$COMPONENTS_DIR/commands" ]; then
    info "  Deploying commands..."
    for command_dir in "$COMPONENTS_DIR/commands"/*/; do
      [ -d "$command_dir" ] || continue
      local_name="$(basename "$command_dir")"
      # commands/_shared holds the blocks the commands share: it merges into skills/_shared
      case "$local_name" in .*) continue ;; esac
      [ -f "$command_dir/SKILL.md" ] || [ "$local_name" = "_shared" ] || continue
      if is_skipped_part "$command_dir"; then
        continue
      fi
      make_room ".claude/skills/$local_name"
      copy_dir "$command_dir" "$TARGET_DIR/.claude/skills/$local_name"
    done
  fi

  # 4. Deploy context
  if [ -d "$COMPONENTS_DIR/context" ]; then
    info "  Deploying context..."
    copy_dir "$COMPONENTS_DIR/context" "$HOME/.garura/core/context"
  fi

  # 5. Transform and write config.yaml
  if [ -f "$SRC_CONFIG" ]; then
    info "  Writing config..."
    mkdir -p "$TARGET_DIR/.garura/core"
    config_content="$(cat "$SRC_CONFIG")"
    transform_config "$config_content" "$PROJECT_NAME" > "$TARGET_DIR/.garura/core/config.yaml"
    update_config --keep-config
  fi

  # 6. Create project directories, and move earlier work into the layout under .garura/
  info "  Creating project structure..."
  mkdir -p "$TARGET_DIR/.garura/project/issues"
  move_layout

  # 7. The project's instructions: CLAUDE.md, or CLAUDE.md.new beside one that is there
  write_claude_md

  # 8. The context system
  install_context_system
  install_tools
  install_gitignore

  # 9. Record the installed version
  mkdir -p "$(dirname "$VERSION_FILE")"
  echo "$INSTALLED_VERSION" > "$VERSION_FILE"
  write_manifest
  stop_if_context_check_failed

  ok ""
  ok "Garura $INSTALLED_VERSION initialized successfully!"
  ok ""
  ok "Project structure created:"
  ok "  .claude/agents/      — Agent definitions"
  ok "  .claude/skills/      — Commands and skills"
  ok "  .claude/rules/garura-context.md — The context guide every agent reads"
  ok "  .garura/core/tools/context/ — The context tool"
  ok "  .garura/core/tools/   — The tools commands and skills run"
  ok "  .garura/core/    — Context and config"
  ok "  .garura/product/ — The product model, the screens and the technical design"
  ok "  .garura/project/ — Each issue's plan, records and review"
  ok "  $(printf '%-21s' "$SURFACE")— AI instructions"
  ok "  .garura/core/garura-version — the installed Garura version"
  ok ""
  ok "Next steps:"
  ok "  1. Review and customize ${SURFACE:-CLAUDE.md} for your project"
  ok "  2. Update .garura/core/config.yaml with your repo details"
  ok "  3. Start developing with Claude Code!"

# ===================================================================
# UPGRADE MODE — Non-destructive update
# ===================================================================

else
  PREVIOUS_VERSION="unknown (installed before versions were recorded)"
  if [ -f "$VERSION_FILE" ]; then
    PREVIOUS_VERSION="$(cat "$VERSION_FILE")"
  fi
  info "Upgrading Garura in $TARGET_DIR..."
  info "  Existing installation detected."
  info "  From: $PREVIOUS_VERSION"
  info "  To:   $INSTALLED_VERSION"

  # 0. An install before the 11 commands left no list of its parts: take them out of the way first
  earlier="$COMPONENTS_DIR/plays/install-garura/scripts/earlier_parts.py"
  if [ -f "$earlier" ]; then
    python3 "$earlier" --target "$TARGET_DIR" --source "$SRC_DIR" --version "$PREVIOUS_VERSION"
  fi

  # 1. Upgrade agents (overwrite managed files)
  if [ -d "$COMPONENTS_DIR/agents" ]; then
    info "  Upgrading agents..."
    deploy_agents "$COMPONENTS_DIR/agents" "$TARGET_DIR/.claude/agents"
  fi

  # 2. Upgrade skills (overwrite managed, honoring EXCLUDED_SKILLS)
  if [ -d "$COMPONENTS_DIR/skills" ]; then
    info "  Upgrading skills..."
    deploy_skills "$COMPONENTS_DIR/skills" "$TARGET_DIR/.claude/skills"
  fi

  # 3. Upgrade commands → .claude/skills/ (a command installs like a skill; the plays folder
  #    holds only the admin tools install-garura and uninstall-garura and is never installed)
  if [ -d "$COMPONENTS_DIR/commands" ]; then
    info "  Upgrading commands..."
    for command_dir in "$COMPONENTS_DIR/commands"/*/; do
      [ -d "$command_dir" ] || continue
      local_name="$(basename "$command_dir")"
      # commands/_shared holds the blocks the commands share: it merges into skills/_shared
      case "$local_name" in .*) continue ;; esac
      [ -f "$command_dir/SKILL.md" ] || [ "$local_name" = "_shared" ] || continue
      if is_skipped_part "$command_dir"; then
        continue
      fi
      make_room ".claude/skills/$local_name"
      copy_dir "$command_dir" "$TARGET_DIR/.claude/skills/$local_name"
    done
  fi

  # 4. Upgrade context
  if [ -d "$COMPONENTS_DIR/context" ]; then
    info "  Upgrading context..."
    copy_dir "$COMPONENTS_DIR/context" "$HOME/.garura/core/context"
  fi

  # 5. Keep the config and add the settings it lacks; write config.yaml.new to compare
  if [ -f "$SRC_CONFIG" ]; then
    info "  Writing config.yaml.new (to compare)..."
    config_content="$(cat "$SRC_CONFIG")"
    transform_config "$config_content" "$PROJECT_NAME" > "$TARGET_DIR/.garura/core/config.yaml.new"
    update_config
  fi

  # 6. Move earlier work into the layout under .garura/ (#1119)
  move_layout

  # 6b. Write CLAUDE.md.new for user to diff/merge
  write_claude_md

  # 7. The context system (the tool is replaced; its settings are kept)
  install_context_system
  install_tools
  install_gitignore

  # 8. Record the installed version
  echo "$INSTALLED_VERSION" > "$VERSION_FILE"
  write_manifest
  stop_if_context_check_failed

  ok ""
  ok "Garura upgraded successfully: $PREVIOUS_VERSION -> $INSTALLED_VERSION"
  ok ""
  ok "Updated (overwritten):"
  ok "  .claude/agents/              — Agent definitions"
  ok "  .claude/skills/              — Commands and skills"
  ok "  ~/.garura/core/context/  — Context (practices, templates)"
  ok ""
  ok "Review these files for changes:"
  ok "  .garura/core/config.yaml.new  — diff with config.yaml"
  ok "  CLAUDE.md.new                     — diff with CLAUDE.md"
  ok ""
  ok "Preserved (not touched):"
  ok "  .garura/product/, .garura/project/ — Your product model, design, plans and records (moved, never changed)"
  ok "  .garura/core/config.yaml — Your config (settings it lacked were added with their defaults)"
  ok "  CLAUDE.md                — Your AI instructions"
  ok "  .claude/settings.json    — Your Claude settings"
fi
