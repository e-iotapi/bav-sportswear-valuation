# Slide design system (PowerPoint spec)

- **Source of the look:** `project/deck.css` and `project/slides/*.html`, the same files as the Slides artifact https://claude.ai/artifact/MjhENbLY8HNSAJKU7fqND5.
- **Canvas:** 13.333 × 7.5 in.
- **Units:** the HTML uses px on a 1920 × 1080 canvas, so 1 in = 144 px and 1 pt = 2 px.
- **What is fixed:** every box below. Content is fitted into its box; boxes don't move.
- **How content fits:** when text doesn't fit, its type shrinks down to the floor. If it still doesn't fit, split the slide.

## 1. Tokens

### Colours

| Token | Hex | Use |
|---|---|---|
| paper | #FAF8F5 | Background of every content slide |
| white | #FFFFFF | Chart panel fill |
| ink | #16120F | Headings, description and body text; table header fill |
| muted | #5E554E | Secondary text, source line, footer |
| rust | #B8390F | Eyebrow, page number, bullet markers, agenda numbers, description rule, dotted rule under a neutral key figure |
| line | #E4DED7 | Panel border, table row rules, agenda rules |
| chip | #F2EEEA | Spare light fill (not used for key figures) |
| hero | #EE4B1F | Halftone background only. Never a data or company colour |
| adidas | #16120F | Company colour (D-063) |
| PUMA | #E0301E | Company colour (D-063) |
| On | #C28A00 | Company colour (D-063) |

### Type

- **Fonts** (all on Google Fonts, so they work in Google Slides; install them for PowerPoint):
  - **Barlow** for all text, charts included. It is a DIN-based grotesk, the same type family as adidas (AdihausDIN) and PUMA (FF DIN).
  - **Jersey 15** (one weight) for all headings: slide headings 36 pt, section titles 52 pt, agenda/summary headings 20–21 pt, summary company names 19 pt. It is a pixel face close to Doto but readable.
  - **Barlow Condensed** ExtraBold for key-figure values and the split stat (40 pt); the split stat is no longer in Doto.
  - **Doto** for the dot-matrix roles: cover and Q&A titles, section numbers, takeaway/agenda/summary numerals, page numbers, figure bibs and the split stat.
  - Wherever older notes below say "Barlow", read Barlow.

| Role | pt | Weight | Line spacing | Notes |
|---|---|---|---|---|
| Doto cover title | 84 | Black | 0.95 | Image: `assets/cover_title.png` |
| Doto Q&A | 150 | Black | 0.95 | Image: `assets/qa_title.png` |
| Agenda number (Doto) | 32 | Black | 1.0 | Colour rust. If Doto is missing, use Barlow Bold |
| Heading | 28 | Bold | 1.1 | Letter spacing −0.5 pt; the topic in a few words, 1 line; floor 24 pt |
| Description | 14 | Regular | 1.25 | Ink; the finding, at most 2 lines; floor 12 pt |
| Key figure value | 32 (content) / 22 (hero) | ExtraBold | 1.1 | |
| Agenda heading | 18 | Bold | 1.15 | |
| Takeaways (L3) | 13 | lead Bold ink + support Regular muted | 1.3 | 9 pt gap between items; floor 11 pt |
| Takeaways (L3b, L4) | 12 | lead Bold ink + support Regular muted | 1.3 | Floor 10 pt |
| Lede | 14 | Regular | 1.3 | Muted |
| Agenda description | 13 | Regular | 1.3 | Muted |
| Table body | 12 | Regular, first column Bold | 1.25 | Floor 9 pt |
| Table header | 12 | SemiBold | 1.25 | Paper text on ink |
| Eyebrow | 12 | Bold, CAPS | — | Letter spacing 1.5 pt; rust |
| Hero chip | 15 | SemiBold | 1.4 | Ink on a paper box |
| KPI label, source, footer, page number | 12 | Regular (page number Bold rust) | — | Muted |

## 2. Fixed furniture

These apply to every content slide (layouts 2 to 6).

| Element | x | y | w | h | Spec |
|---|---|---|---|---|---|
| Background | 0 | 0 | 13.333 | 7.5 | Paper, solid fill |
| Corner motif | 11.111 | 0 | 2.222 | 2.222 | `assets/corner.png` (transparent) |
| Eyebrow | 0.889 | 0.889 | 9.028 | 0.21 | `0X · SECTION NAME` |
| Heading | 0.889 | 1.167 | 9.028 | 0.43 | One line, top-anchored |
| Description rule | 0.889 | 1.75 | 0.042 (3 pt) | 0.5 | Rust vertical bar, full height of the text |
| Description text | 1.097 | 1.75 | 8.82 | 0.5 | 2 lines max, 0.167 in right of the rule |
| **Content band** | 0.889 | 2.389 | 11.556 | 4.167 | Ends at y 6.556. Nothing goes outside it |
| Footer left: source | 0.889 | 6.889 | 9.4 | 0.21 | `Source: …`, 12 pt muted, 1 line. No deck or group name |
| Page number | 10.444 | 6.889 | 2.0 | 0.21 | Right-aligned, `07 / 23`, Bold rust |

- **Margins:** 0.889 in on the left, right and top.
- **Line:** no rule under the heading; the description carries its own rust rule on the left.
- **Heading and description width:** both stop at 9.92 in so they never touch the corner motif.

## 3. Components

- **Chart panel:**
  - White rectangle with a 1 pt #E4DED7 border.
  - The chart PNG sits inside with 0.167 in padding.
  - Fit the PNG to the inner box keeping its aspect ratio, and centre it on both axes.
  - Charts come from `deliverables/charts/png/`. They are transparent and drawn for white.
- **Bullets:** a square marker `■` in rust, a hanging indent of 1.1 em, ink text, and 2 to 4 per slide.
- **Key figure** (no box, no fill):
  - **Content slides:**
    - Value: 32 pt ExtraBold ink.
    - Under the value: a 3 pt round-dot line (PowerPoint dash "Round Dot") in the company colour, or rust for a neutral figure. It runs the full column width, 0.1 in below the value.
    - Label: 12 pt muted, 0.08 in below the dotted line.
    - Columns are split by a 1 pt #E4DED7 vertical hairline, with 0.278 in padding either side. The first column has no hairline.
  - **Hero slides:**
    - Value: 22 pt, in a paper chip sized to the text, with the same dotted line along the chip's bottom edge.
    - Label: 12 pt ink, in its own paper chip below.
- **Table** (league standings style):
  - **Header row:** ink fill; text in Jersey 15, 15 pt, paper colour; a 3 pt rust bottom border.
  - **Company columns:** a 0.139 in company dot in the header, with a 1.5 pt paper ring.
  - **Body rows:**
    - Odd rows are filled #F2EEEA, even rows have no fill.
    - The first column is Barlow Condensed Bold 13.5 pt, with a 3 pt rust round-dot left border.
    - Numeric columns are Barlow Condensed SemiBold 14 pt, right-aligned.
  - **Last row:** 2 pt ink bottom border.
  - **Lines:** no vertical rules.
  - **Cell padding:** 0.139 in on the sides, 0.083 in top and bottom.
- **Hero chip:** a paper rectangle behind 15 pt SemiBold ink text, with 0.042 / 0.139 in padding, centred.

## 4. Layouts

All coordinates below are in inches.

### L1 Cover (hero)

| Element | x | y | w | h |
|---|---|---|---|---|
| Background image `assets/cover_bg.png` | 0 | 0 | 13.333 | 7.5 |
| Title image `assets/cover_title.png` | 1.111 | 1.639 | 11.111 | 2.222 |
| Subtitle chip, centred on x 6.667 | — | 4.083 | ≤ 11.111 | 0.4 |
| 4 key figures (chips), columns, gap 0.167 | 0.889 + i × 2.931 | 5.361 | 2.764 | 0.944 |
| Footer: date right (ink) | 0.889 | 6.889 | 11.556 | 0.21 |

There is no page number on this slide.

### L2 Agenda

- **Grid:** 2 columns of 5.528 in with a 0.5 in gap. There are 3 rows of 1.222 in each, starting at y 2.389.
- **Order:** column-first, so 01–03 are on the left.
- **Each row:**
  - A 1.5 pt line rule on top.
  - A number box of 0.833 in.
  - A heading, then a description below it.

### L3 Chart + takeaways

| Element | x | y | w | h |
|---|---|---|---|---|
| Chart panel | 0.889 | 2.389 | 6.667 | 4.167 |
| Image box inside it | 1.056 | 2.556 | 6.333 | 3.833 |
| Takeaways | 7.889 | 2.389 | 4.556 | 4.167 |

One visual means more text: 3–4 takeaways, each a **bold ink lead** (a few words) followed by one or two supporting lines in muted 13 pt.

### L3b Two visuals (never more than two per slide)

| Element | x | y | w | h |
|---|---|---|---|---|
| Left panel | 0.889 | 2.389 | 5.611 | 2.639 |
| Right panel | 6.833 | 2.389 | 5.611 | 2.639 |
| Image box in each | panel + 0.167 | panel + 0.167 | 5.278 | 2.306 |
| Takeaways under each panel | panel x | 5.167 | 5.611 | 1.389 |

Each panel gets 2 takeaways (bold lead + support, 12 pt). Use this when two charts make one point together.

This layout is the default for any chart.

### L4 Very wide chart (PNG aspect ≥ 3)

| Element | x | y | w | h |
|---|---|---|---|---|
| Chart panel | 0.889 | 2.389 | 11.556 | 2.5 |
| Image box inside it | 1.056 | 2.556 | 11.222 | 2.167 |
| Takeaways, 2 × 2 grid (columns 5.5 in, gap 0.556 in), filled row-first; bold lead + support, 12 pt | 0.889 | 5.111 | 11.556 | 1.444 |

### L5 Table

- **Table box:** x 0.889, y 2.389, w 11.556, h ≤ 4.167.
- **Column widths:** the first (label) column takes about 15%; the rest share the remaining width equally, unless the content needs otherwise.

### L6 Conclusion

| Element | x | y | w | h |
|---|---|---|---|---|
| 3 key figures, columns of 3.852 split by hairlines | 0.889 + i × 3.852 | 2.389 | 3.852 | 1.0 |
| Lede (≤ 2 lines, muted) | 0.889 | 3.861 | 11.556 | 0.6 |
| Table | 0.889 | 4.583 | 11.556 | ≤ 1.972 |

The table body uses 13 pt type.

### L7 Closing / Q&A (hero)

| Element | x | y | w | h |
|---|---|---|---|---|
| Background image `assets/closing_bg.png` | 0 | 0 | 13.333 | 7.5 |
| Title image `assets/qa_title.png` | 1.111 | 1.181 | 11.111 | 2.014 |
| Chip, centred | — | 3.472 | ≤ 11.111 | 0.45 |
| 2 key figures (chips), gap 0.222 | 3.0 + i × 3.778 | 5.361 | 3.556 | 0.944 |
| Footer: team names right (ink) | 0.889 | 6.889 | 11.556 | 0.21 |

There is no page number on this slide.

## 4b. Sports graphics, type variations and new layouts (v12)

The theme is a running track, carried by laps, lanes and a dot matrix.

### Section tracker (laps)

- One dot per section sits at x 0.889, y 0.667.
- Dots are 0.097 in across with a 0.069 in gap.
- Finished sections are ink, sections still ahead are #E4DED7, and the current one is a rust pill 0.278 in wide.
- It is drawn as flat ellipses and one rounded rectangle.
- The agenda and executive summary slides show no current dot.

### Lane strip (deck progress)

- Two 1 pt #E4DED7 lane lines run across the full width at y 7.264 and 7.403.
- Between them sits a rust bar at y 7.306, 0.042 in tall, starting at x 0. Its width is 13.333 × slide number ÷ total slides.
- It appears on every content slide and on section slides.

### Takeaway numerals

- Doto 18 pt (15 pt in L3b/L4) in rust: 01, 02, …
- Each takeaway has a 1 pt #E4DED7 rule above it. Square bullets are no longer used.

### Description

- Barlow Light, 15 pt.
- The rule on its left is a 3 pt rust round-dot line, not solid.

### Small caps

Key-figure labels and table headers use 12 pt Bold CAPS with 0.75 pt letter spacing.

### Page number

Doto 14 pt, rust. If Doto is missing, use Barlow Bold.

### Company dot

A 0.125 in circle in the company colour goes before company names in tables and in the summary.

### Font variations

Doto Black, Barlow ExtraBold, Bold, Regular and Light, plus Light Italic for section subtitles and verdicts.

### LS Executive summary

| Element | x | y | w | h |
|---|---|---|---|---|
| Heading (`Executive summary` eyebrow) | furniture | | | |
| **Summary line** (one sentence: value vs price for each company) | description slot | | | |
| 3 key messages (rows separated by 1 pt rules) | 0.889 | 2.389 | 7.333 | 4.167 |
| Verdict column (1 pt rule on its left) | 8.667 | 2.389 | 3.778 | 4.167 |

- **Key messages:** each row has a Doto 32 pt rust numeral, a 17 pt Bold lead, then 13 pt muted support.
- **Verdict column:** under the header `VALUE VS PRICE, BY LANE`, one lane per company. Each lane has a Doto lane number (#E4DED7, 28 pt), the company dot and name (16 pt Bold), and an italic verdict (13 pt). A 2 pt #E4DED7 round-dot lane line runs under each lane.

### LD Section title (paper background)

| Element | x | y | w | h |
|---|---|---|---|---|
| `assets/section_track.png` | 6.667 | 0 | 6.667 | 7.5 |
| `LAP 03 / 08` (12 pt Bold CAPS rust) | 0.889 | 0.889 | 6 | 0.21 |
| Section number (Doto 160 pt rust, rasterise with the installed Doto, `~/.local/share/fonts/doto/Doto-Bold.ttf`) | 0.889 | 1.167 | 5 | 2.0 |
| Section title (48 pt Bold) | 0.889 | 3.389 | 6.944 | 0.8 |
| One-liner (16 pt Light Italic muted) | 0.889 | 4.236 | 6.25 | 0.5 |
| Lap strip: 8 labels 0.694 in wide with a 0.194 in gap | 0.889 | 6.111 | 6.944 | 0.4 |
| Lane strip | as on content slides | | | |

Each lap label is 12 pt. Above it is a 3 pt rule: solid ink for a finished section, solid rust for the current one, and #E4DED7 round-dot for sections ahead.

### Race bib (figure tag)

- Pinned on the top edge of every chart panel at panel x + 0.139, panel y − 0.139.
- Ink rectangle, about 0.97 × 0.25 in.
- Text `FIG 07` in Doto 12 pt paper, between two paper dots 0.056 in across.
- Number the figures in deck order.

### Split stat

- One headline number, set like a stopwatch readout.
- A 3 pt rust round-dot rule above it.
- Value in Barlow Condensed ExtraBold 40 pt ink; label 12 pt Bold CAPS muted, beside the value on the baseline.

### Finish flag

- A chequered block, 5 × 3 squares of 0.056 in in ink and paper.
- Placed at the right end of the lane strip, x 13.056, y 7.25.
- Only on the conclusion slide, the last content slide.

### L5b Table + figure

| Element | x | y | w | h |
|---|---|---|---|---|
| Table (≤ 5 rows × 4 columns, 12 pt) | 0.889 | 2.389 | 5.556 | ≤ 2.4 |
| 2 takeaways under the table | 0.889 | 5.194 | 5.556 | 1.36 |
| Chart panel (with bib) | 6.778 | 2.389 | 5.667 | 2.917 |
| Image box inside the panel | 6.944 | 2.556 | 5.333 | 2.583 |
| Split stat under the panel | 6.778 | 5.556 | 5.667 | 0.9 |

### Sportswear graphics in dots

- **Made by:** `dot_graphics.py`. The PNGs are transparent and 2×.
- **The four graphics:**

  | File | Shape | Colours |
  |---|---|---|
  | `assets/dots_shoe.png` | Running shoe | Hero-orange upper, ink sole |
  | `assets/dots_ball.png` | Football | Pink panels, ink patches |
  | `assets/dots_jersey.png` | Jersey | Orange body, ink sleeve trim |
  | `assets/dots_stopwatch.png` | Stopwatch | Rust case, ink hand |

- **Design:** generic shapes, no brand marks.
- **Where they go:**
  - **Section title slide:** one graphic beside the Doto number at x 3.889, y 1.736, w 3.194, h 1.597 (the shoe is 2:1). Cycle shoe, ball, jersey and stopwatch through the sections.
  - **Table + figure slide:** the stopwatch sits at the right end of the split stat, x 11.681, y 5.736, 0.764 × 0.840.
- **Limit:** at most one dot graphic per slide, and none on chart or table slides, so the charts stay clean.

## 5. Assets (`deliverables/slides/template/assets/`, all 2×)

| File | Size (px) | Background | Placement |
|---|---|---|---|
| `cover_bg.png` | 3840×2160 | opaque | Full bleed, L1 |
| `closing_bg.png` | 3840×2160 | opaque | Full bleed, L7 |
| `corner.png` | 640×640 | transparent | Top-right on every content slide |
| `cover_title.png` | 3200×640 | transparent | L1 title box (text centred inside) |
| `qa_title.png` | 3200×580 | transparent | L7 title box |
| `section_track.png` | 1920×2160 | transparent (inner field paper) | LD, right half |

To regenerate the assets, re-render the matching SVG or text from `project/slides/*.html`.

## 6. Rules

- **Company colours** are for marking companies only: chart series and the dotted line under a key figure. Furniture uses rust and ink.
- **No effects:** no shadows, gradients or rounded corners. Every shape is a flat rectangle, line or picture.
- **One look per layout:**
  - Every slide of a layout uses the same boxes.
  - A chart never changes the panel size; only the PNG fit inside the panel changes.
- **Slide text:** no mention of the course, AI or agents.
