# Synthesis refresh status (2026-11-26)

- Refreshed model-derived figures in `findings/SYNTHESIS.md` §§0, 3–8 from `model/.vals.pkl`; updated the Phase 5 issue list against the re-check and D-037–D-041; added §11 Q&A decision comparisons using the fixlog before/after table.
- Current final values: adidas EUR 144.63 (HOLD, −13.99%), PUMA EUR 19.14 (SELL, −16.96%), On USD 38.86 (BUY, +23.45%) [model: Summary!B33:D35].
- Verified all 11 chart filenames listed in §8 exist in `model/charts/`. Focused value checks against `.vals.pkl` and `git diff --check` passed.
- Numbers that could not be traced: none among the refreshed model figures. On's reverse-DCF implied growth is `outside grid`, so no numeric estimate is reported [model: Summary!D36].
- Open Phase 5 limitations retained in the synthesis: B2 valuation-date SNB source timing, B8 filing-page citations in ratio notes, and the literal `96` in `Checks!D159` [findings/verification/phase5_recheck_2026-11-26.md].
