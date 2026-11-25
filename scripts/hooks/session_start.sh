#!/usr/bin/env bash
# SessionStart: inject the shared truth (STATE + recent checkpoints) into context.
cd "${CLAUDE_PROJECT_DIR:-.}" || exit 0
echo "=== memory/STATE.md (read memory/DECISIONS.md before making assumptions) ==="
cat memory/STATE.md 2>/dev/null
echo
echo "=== recent git checkpoints ==="
git log --oneline -8 2>/dev/null
exit 0
