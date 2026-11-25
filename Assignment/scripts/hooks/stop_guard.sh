#!/usr/bin/env bash
# Stop / SubagentStop: enforce the truth protocol, then checkpoint to git.
#  - facts.csv changed  -> must pass Assignment/scripts/validate_facts.py
#  - work files changed -> Assignment/memory/STATE.md must also have changed
# Exit 2 sends the message back to the agent so it fixes things before stopping.
# On the retry (stop_hook_active=true) we never block again, to avoid loops.
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
git rev-parse --git-dir >/dev/null 2>&1 || exit 0

input=$(cat)
active=$(jq -r '.stop_hook_active // false' <<<"$input" 2>/dev/null)
event=$(jq -r '.hook_event_name // "Stop"' <<<"$input" 2>/dev/null)
agent=$(jq -r '.agent_type // empty' <<<"$input" 2>/dev/null)
[ -n "$agent" ] || { [ "$event" = SubagentStop ] && agent=subagent || agent=orchestrator; }

# Serialise parallel agents finishing at once.
exec 9>"$(git rev-parse --git-dir)/checkpoint.lock"
flock -w 30 9 || exit 0

changed=$( { git diff --name-only HEAD 2>/dev/null; git ls-files --others --exclude-standard; } | sort -u)
[ -n "$changed" ] || exit 0

if [ "$active" != true ]; then
  if grep -qx 'Assignment/data/facts.csv' <<<"$changed"; then
    if ! out=$(python3 Assignment/scripts/validate_facts.py 2>&1); then
      printf 'Assignment/data/facts.csv failed validation. Fix these before stopping:\n%s\n' "$out" >&2
      exit 2
    fi
  fi
  if grep -qv '^Assignment/memory/' <<<"$changed" && ! grep -qx 'Assignment/memory/STATE.md' <<<"$changed"; then
    printf 'You changed files but did not update Assignment/memory/STATE.md. Update your row (status, outputs, open questions, next step) and log any assumptions in Assignment/memory/DECISIONS.md, then stop.\nChanged:\n%s\n' "$changed" >&2
    exit 2
  fi
fi

git add -A
git commit -q -m "checkpoint($agent): $(date '+%F %T')" -m "$(git diff --cached --stat HEAD 2>/dev/null | tail -1)" || true
exit 0
