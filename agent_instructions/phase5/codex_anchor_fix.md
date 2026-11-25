You are the MODEL BUILDER, running as a Codex CLI agent in the repo root. The Phase 5 fixes are done (findings/model/fixlog_phase5.md). Apply ONE more orchestrator decision: D-046 in memory/DECISIONS.md, the margin-anchor order, which supersedes the fallback in D-039 and D-044.
Read: CLAUDE.md, agent_instructions/model-builder.md, memory/DECISIONS.md (D-037 onwards, especially D-046), findings/model/fixlog_phase5.md and model/build_model.py.
DO:
1. Find the published medium-term margin targets.
   - On: read data/raw/on/on-IR-investor-day-2026.pdf with pdftotext and look for mid-/long-term targets (gross margin, adjusted EBITDA margin).
   - adidas: look in data/raw/adidas/ (annual reports FY2024–25 outlook sections, the Q3-2026 release) for a stated medium-term operating margin ambition.
   - PUMA: look in its FY2025 annual report outlook and the Q3-2026 release for any medium-term target.
   - Cite source_id and page for each. If no explicit target exists, write NOT FOUND and fall to rule 2 (FY2025 recast margin) or rule 3 (PUMA).
2. Put each anchor on the Assumptions sheet with its source and D-046, and keep the FY21–24 average as a labelled downside-sensitivity row on the Summary.
3. Rebuild with saved model/BAV_Sportswear_Model.xlsx - recalculating with `formulas` ...
all 155 checks TRUE
charts + notes written
done; every Checks row must be TRUE. Regenerate the charts and model/.vals.pkl.
4. Append to findings/model/fixlog_phase5.md a section "D-046 anchor change", with a before/after table per company: anchor margin, value per share, upside, signal and terminal value % of EV.
5. memory/STATE.md: edit only the model-builder row, as one small targeted edit.
Never invent numbers. Do not edit facts.csv or other agents' files.
