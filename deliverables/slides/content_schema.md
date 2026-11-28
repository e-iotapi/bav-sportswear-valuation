# content.json schema (v2, for build_pptx.py and the slide design in template/DESIGN_SPEC.md)

```
{
  "meta": {
    "subtitle": str,                       # cover chip, one line
    "date": "25 November 2026",            # cover footer (right)
    "team": "[Team names]",                # closing footer (right)
    "sections": [ {"name": str, "oneliner": str, "agenda": str} x 6 ]   # laps 01..06; agenda = what it covers, one line
  },
  "slides": [ { "id": str, "layout": <layout>, "section": 1..6 | null, ...fields per layout..., "source": str, "notes": str } ]
}
```

Common fields on content layouts (agenda, summary, chart, pair, wide, table, combo, conclusion):
- `eyebrow`: e.g. "03 · Financial analysis" (agenda: "Agenda", summary: "Executive summary")
- `heading`: the topic in a few words, ONE line, <= 38 characters (Jersey 15, 36 pt, 9 in wide)
- `description`: the finding with the number that proves it, <= 2 lines, <= 150 characters (agenda has none)
- `source`: "Source: valuation workbook, tab X; …" one line, <= 120 characters (footer)
- takeaway = {"lead": "3-6 words.", "support": "one or two lines with the number, <= 120 chars"}

Layouts:
| layout | extra fields |
|---|---|
| cover | `figures`: 4 × {value, label, company: "adidas"/"PUMA"/"On"/null} |
| agenda | (none; uses meta.sections) |
| summary | `messages`: 3 × takeaway (lead <= 40 chars); `lanes`: 3 × {company, verdict (<= 70 chars, value vs price, no buy/sell)} |
| section | (section number; title/oneliner from meta.sections) |
| chart | `image` (png file name in deliverables/charts/png/) OR `native` (one of "roic_spread", "ccc", "football"); `takeaways`: 3–4 |
| pair | `images`: [png, png]; `takeaways`: [[2 takeaways], [2 takeaways]] (each support <= 90 chars) |
| wide | `image` (aspect >= 3); `takeaways`: 4 (support <= 90 chars) |
| table | `table`: {header: [..], rows: [[..]..], company_cols: true/false} — <= 9 rows, <= 4 columns; header[0] is the row-label column |
| combo | `table` (<= 5 rows × 4 cols), `takeaways`: 2, `image`, `stat`: {value, label} |
| conclusion | `figures`: 3 × {value, label, company}; `lede`: <= 2 lines; `table`: 3 rows × 4 cols |
| closing | `chip`: one line; `figures`: 2 × {value, label, company} |

Rules: every number traces to model/.vals.pkl, deliverables/charts/chart_data.json, data/facts.csv or findings/. No final value, no
buy/hold/sell, no upside %, no reverse DCF, no Blume beta. Final value = scenario-weighted DCF, peers as a cross-check (D-073); upside % vs price allowed on slides 3 and 27. No mention of course,
modules, AI, agents or decision codes.
