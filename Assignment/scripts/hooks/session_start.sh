#!/usr/bin/env bash
# SessionStart: inject the shared truth (STATE + recent checkpoints) into context.
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
echo "=== Assignment/memory/STATE.md (read Assignment/memory/DECISIONS.md before making assumptions) ==="
cat Assignment/memory/STATE.md 2>/dev/null
echo
echo "=== recent git checkpoints ==="
git log --oneline -8 2>/dev/null
exit 0
