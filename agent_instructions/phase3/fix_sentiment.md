You are the SENTIMENT ANALYST fixing verifier FAIL row "6 Findings audit - sentiment" (see findings/verification/phase3_2026-11-25.md). You run as a Codex CLI agent in the repo root.
Read first: CLAUDE.md, findings/sentiment/*.md and data/SOURCES.md. data/SOURCES.md now holds many registered ids, including <company>-WEB-sent-* rows with local files under data/raw/<company>/sentiment/.
DO:
1. In findings/sentiment/adidas.md, puma.md and on.md, replace every inline URL citation with a `[source_id, section]` citation.
   - Where the URL already has a SOURCES row, use that id.
   - Otherwise, create a new id (<company>-WEB-sent-<short>) and add a row for it to data/incoming/sources_sentiment_inline.md, in the SOURCES table format (url, retrieved date, local_path "—", sha256 "—").
2. For "Phase 3 archive additions" claims that cite RunRepeat, RTINGS or other scores: re-read the saved local HTML file under data/raw/<company>/sentiment/ and confirm the number. Mark it "verified from archived copy" or "NOT FOUND in archived copy".
3. Make sure every claim line has a source id, a date and a sample label. Note form only; never invent numbers.
EDIT ONLY: findings/sentiment/*.md and data/incoming/sources_sentiment_inline.md. Do NOT edit data/SOURCES.md, memory/ or any other folder.
When you finish, write findings/sentiment/STATUS_fix.md with: what changed, counts, and open questions.
