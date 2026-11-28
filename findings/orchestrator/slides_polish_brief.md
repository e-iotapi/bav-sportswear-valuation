# Brief: polish the deck and update the Google Slides master (2026-11-28)

You are the Slides worker for the BAV sportswear valuation project. Read CLAUDE.md, memory/STATE.md and the D-063..D-077 entries in memory/DECISIONS.md first.

## Files
- Builder: deliverables/slides/build_pptx.py (+ slide_charts.py, content.json, template/). Output: deliverables/slides/Valuing_the_Race.pptx and contact_sheet.png.
- Numbers are FINAL (D-072 model, D-073 method A). Do not change any number; content.json values must keep matching model/.vals.pkl.
- Google Slides master (user's new link, keep this same file and link): https://docs.google.com/presentation/d/1h39EPEof2U9C67edhDzp4hbTcmq4s0GRWJLDz1XtoaM/edit
- A Firefox MCP session is open on that deck and signed in. Use the Firefox MCP tools (mcp__firefox__*) for Google Slides.

## User requirements (their words, summarised)
1. Titles in **Doto**. That covers the slide headings, section-divider names and the cover title.
2. All subheadings in **Jersey 20**. That covers the eyebrow/kicker, agenda and exec-summary heads, the takeaway lead-ins, the lane company names and the table header cells.
3. Body text stays Barlow.
4. All text well set. No text overflows its box or overlaps other text, and there's enough space between text blocks.
5. Every picture and chart is well aligned: edges line up with the grid, nothing is cropped or stretched, and the panels are consistent.

## Already done by the orchestrator (verify, then keep or improve)
- build_pptx.py font roles: added 'title' (Doto Bold) and 'sub' (Jersey 20). The slide heading and section name use 'title'. The eyebrow, takeaway leads and former Jersey 15 uses use 'sub'. Backup: scratchpad build_pptx.bak.py.
- **Root cause of the serif text in Google Slides:** the pptx used family names "Barlow Light", "Barlow SemiBold" and "Barlow Condensed SemiBold/ExtraBold". Google Slides doesn't recognise these, so it fell back to a serif font. They're now mapped to the base families "Barlow" and "Barlow Condensed" with the bold flag. Keep only base Google Fonts family names: Barlow, Barlow Condensed, Doto, Jersey 20.
- Jersey 20 is installed at ~/.local/share/fonts/bav/Jersey20-Regular.ttf and used for measuring.
- Not yet rebuilt or checked.

## Also fix (charts too small to read in the last contact sheet)
Revenue and margins (slide 10), EVA labels (15), scenarios (22) and the football field (25).

## Steps
1. Rebuild with `.venv/bin/python deliverables/slides/build_pptx.py`. Doto is wide, so fix any fit() floor error by adjusting box geometry or size rules, not by cutting content.
2. Render every slide. ONLYOFFICE is a flatpak, org.onlyoffice.desktopeditors; convert the pptx to PDF/PNG headlessly. Look at each slide image yourself. Check for overflow, overlap, tight spacing, misaligned or cropped pictures, and fonts that aren't the four named families.
3. Fix the root causes in build_pptx.py and rebuild. Repeat until every slide is clean. Regenerate deliverables/slides/contact_sheet.png.
4. Update the Google master in Firefox, keeping the same file:
   - File > Import slides > Upload Valuing_the_Race.pptx > import all.
   - Then delete the old slides so only the new 28 remain, in order.
   - Check in the editor that Doto, Jersey 20 and Barlow render (not serif). Check every slide for overflow and alignment, and fix any remaining issue in the Google editor.
   - Don't change sharing. Don't delete the file.
5. Log a D-NNN entry in memory/DECISIONS.md (the next free number) and update the `slides` row in memory/STATE.md.
6. Finish with a short report: what changed, the slides you fixed, any issue left, and confirmation that the Google master shows the new 28 slides. Write it to findings/orchestrator/slides_polish_report.md as well.

Do not commit. No AI or agent wording in the deck.

## Top priority (user, added later)
This is a reading deck, sent out and read on screen, not a deck for presenting. **Readability comes first**, ahead of visual flair:
- Body text no smaller than about 12 pt. Takeaway text should be comfortable to read.
- Charts need labels a reader can read without zooming.
- Allow full-sentence takeaways and enough detail for someone reading alone. Trim decoration (halftone graphics, oversized numerals) where it costs space or legibility.
- High contrast; no muted grey on small text.
- Keep generous spacing between blocks.

## More user requirements (added later, also top priority)
- **Big charts get their own slide.** Any chart that needs size to be read (football field, WACC×g sensitivity grid, scenarios, EVA, ROIC vs WACC, cash conversion cycle, DuPont, peer multiples, revenue/margins, and any other dense chart) goes on its own slide. The chart fills the slide, with the title and at most one short line of text. Takeaways go on a separate text slide before or after it. The slide count can grow, so update the page numbers and lap trackers.
- **Look good:** consistent grid, margins and spacing; aligned edges; balanced whitespace.
- **No AI-style typography:** no typed arrows (→, ←, ⇒, ->), no em dashes used as connectors, no decorative symbols or emoji, no "X → Y" shorthand. Write plain words ("rose from X to Y").
- **Text:** invoke the `academic-writing` skill (Skill tool, skill "academic-writing") and follow its style rules (references/style-rules.md) for all slide text in content.json:
  - concise, readable, plain words, banned words removed
  - a logical flow from slide to slide: industry, then accounting, financials, forecast, cost of capital, valuation, conclusion, with each slide setting up the next
  - keep every number unchanged and traceable
  - run its scripts/lint_draft.py on the extracted slide text and fix what it flags
