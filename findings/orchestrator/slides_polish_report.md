# Slides polish report (2026-11-28, D-078)

## What changed
- Deck rebuilt as a reading deck: **42 slides** (was 28). Page numbers, lap trackers and the progress lane follow the new count.
- Big charts on their own slide (heading + one line + full-width panel), each followed by a takeaway slide in full sentences:
  revenue, margins, DuPont FY25, ROE, ROIC − WACC, EVA, cash cycle, leverage, FCF, WACC build, scenarios, sensitivity, peer multiples, football field.
- Kept as chart + takeaways: five forces, SPACE. Tables: PESTLE/SWOT, recast adjustments, forecast drivers, cost of capital (table + 3 takeaways), conclusion.
- Fonts: Doto for titles (headings, section names, cover "VALUING THE RACE" and "Q&A", now live text, not PNGs); Jersey 20 for eyebrows, takeaway leads, summary heads, lane names, chart titles, table headers; Barlow / Barlow Condensed for everything else. Only base Google Fonts family names in the pptx.
- Readability: text at 12 pt or more (takeaways 13–17 pt, chart labels 12–14 pt); small text dark (#3B3430) instead of grey; description no longer collides with the figure tag (content band moved down to 2.5 in); table header glyphs (rendered as "%") replaced by a company-colour rule.
- Charts redrawn natively from chart_data.json: revenue index, gross/EBIT margins, DuPont FY25, EVA, scenarios, peer multiples, WACC build (plus the existing native ROE, ROIC, CCC, leverage, FCF, SPACE, sensitivity, football field, all with larger labels).
- Decoration trimmed: combo stat numeral and stopwatch removed, grey lane numerals removed, corner graphic off on figure slides, FIG tags in Barlow Condensed.
- Text: academic-writing style rules applied; lint_draft.py on all slide text (incl. notes): 0 hits. No arrows, em dashes, middle dots, semicolons; "bear/bull" now "downside/upside". Numbers unchanged (token check against the previous content.json).

## Slides fixed (old numbering)
- 1, 28: title PNGs replaced by Doto text; closing chip em dash removed.
- 3: lane numerals removed, verdicts as full sentences.
- 5, 6, 7, 9, 10, 12–17, 19, 20, 22–25, 27: description/figure-tag overlap, small grey text, symbols in text.
- 7, 19, 20: table header "%" glyph bug.
- 10, 15, 22, 25 (the four flagged as too small): now native full-slide charts.

## Checks
- build_pptx.py check: all shapes inside the slide, pictures undistorted.
- ONLYOFFICE render of all 42 slides inspected: no overflow or overlap; fonts Doto, Jersey 20, Barlow, Barlow Condensed.
- contact_sheet.png regenerated (42 slides).

## Left open
- Small: ROE chart label "15.4" (adidas FY24) sits next to On's line; the peer-median dotted line crosses two value labels.
- "[Team names]" on the closing slide still a placeholder.
- Google Slides master: see the status below.

## Google Slides master
See the final section of this file (updated after the import).
