"""Write the redesigned slide-template files (deck.css + 7 layout slides) into <root>/project/."""
import json, sys
from pathlib import Path
R = Path(sys.argv[1]); P = R / 'project'; (P / 'slides').mkdir(parents=True, exist_ok=True)
C = json.load(open('/home/eiotapi/Desktop/Acads/BAV/Assignment/deliverables/slides/content.json'))
T2 = '[Heading: the topic in a few words]'
D2 = '[Description: the finding in one or two lines, with the number that proves it]'
B = [('[Lead point.]', '[Support: one or two lines with the number that proves it, and what it means for the valuation.]'),
     ('[Second lead.]', '[Support: driver behind the movement, year and size.]'),
     ('[Third lead.]', '[Support: comparison with the other two companies.]'),
     ('[Fourth lead.]', '[Support: implication or caveat.]')]
B2 = B[:2]
TBL = {'header': ['', '[Column A]', '[Column B]', '[Column C]'], 'rows': [[f'[Row {i}]', '[Cell text]', '[Cell text]', '[Cell text]'] for i in range(1, 8)]}
NUM = {'header': ['[Company]', '[Price]', '[Value 1]', '[Value 2]'], 'rows': [['adidas', '000.00', '000.00', '000.00'], ['PUMA', '00.00', '00.00', '00.00'], ['On', '00.00', '00.00', '00.00']]}
SRC = 'Source: [workbook tab; filing, page]'
S = {
 'cover': {'kpis': [{'value': '[€000.00]', 'label': '[adidas KPI]'}, {'value': '[€00.00]', 'label': '[PUMA KPI]'}, {'value': '[$00.00]', 'label': '[On KPI]'}, {'value': '[Date]', 'label': '[Neutral KPI]'}]},
 'agenda': {'eyebrow': 'Agenda', 'title': '[Heading]', 'bullets': [f'[Section {i}]: [what it covers, one line]' for i in range(1, 7)]},
 'revenue-growth': {'eyebrow': '0X · [Section name]', 'title': T2, 'bullets': B, 'source': SRC, 'desc': D2},
 'dcf-sensitivity': {'eyebrow': '0X · [Section name]', 'title': T2, 'bullets': B, 'source': SRC, 'desc': D2},
 'pestle-swot': {'eyebrow': '0X · [Section name]', 'title': T2, 'table': TBL, 'source': SRC, 'desc': D2},
 'conclusion': {'eyebrow': '0X · Conclusion', 'title': T2, 'desc': D2, 'kpis': [{'value': '[€000 / €000]', 'label': '[adidas: what the two values are]'}, {'value': '[€00 / €00]', 'label': '[PUMA: …]'}, {'value': '[$00 / $00]', 'label': '[On: …]'}], 'bullets': ['', '[Lede: one or two lines of context]', '[optional second sentence]'], 'table': NUM, 'source': SRC},
 'closing': {'title': '[Thank-you line]', 'kpis': [{'value': '[KPI]', 'label': '[Label]'}, {'value': '[KPI]', 'label': '[Label]'}]},
}
FOOT = '[Footer: deck name · group name]'
esc = lambda t: str(t).replace('&', '&amp;').replace('<', '&lt;')

CSS = r""":root {
  --hero: #EE4B1F;     /* decorative halftone only, never a data colour */
  --pink: #E45AA9;
  --ink: #16120F;
  --paper: #FAF8F5;
  --chip: #F2EEEA;
  --white: #FFFFFF;
  --muted: #5E554E;
  --rust: #B8390F;
  --line: #E4DED7;
  --adidas: #16120F;   /* D-063 company colours */
  --puma: #E0301E;
  --on: #C28A00;
}
body { font-family: 'Inter Tight', Arial, sans-serif; color: var(--ink); }
section { background: var(--paper); padding: 128px 128px 160px; }

/* halftone hero (cover, closing) */
.hero { background: var(--hero); padding: 128px; }
.bg { position: absolute; left: 0; top: 0; width: 1920px; height: 1080px; animation: bgin 900ms ease-out both; }
.corner { position: absolute; left: 1600px; top: 0; width: 320px; height: 320px; animation: bgin 700ms ease-out both; }

/* header: eyebrow + clean heading (1 line) + description (max 2 lines) */
.eyebrow { position: absolute; left: 128px; top: 128px; width: 1300px; font-size: 24px; line-height: 30px; font-weight: 700; letter-spacing: 3px; text-transform: uppercase; color: var(--rust); }
.title { position: absolute; left: 128px; top: 168px; width: 1300px; font-size: 56px; line-height: 1.1; font-weight: 700; letter-spacing: -1px; color: var(--ink); }
/* description: the finding, kept apart from the heading by a rust rule on the left */
.desc-box { position: absolute; left: 128px; top: 252px; width: 1300px; border-left: 6px solid var(--rust); padding-left: 24px; font-size: 28px; line-height: 1.25; color: var(--ink); }

/* chart + takeaways */
.panel { position: absolute; left: 128px; top: 344px; width: 960px; height: 600px; background: var(--white); border: 2px solid var(--line); display: flex; align-items: center; justify-content: center; }
.panel img { width: 912px; height: 552px; object-fit: contain; }
.pts { position: absolute; left: 1136px; top: 344px; width: 656px; font-size: 26px; line-height: 1.3; color: var(--muted); padding-left: 30px; list-style: square; }
.pts li { margin-bottom: 18px; }
.pts b { color: var(--ink); font-weight: 700; }
.pts li::marker { color: var(--rust); }

/* very wide chart (aspect >= 3): full width, takeaways in a 2 x 2 grid below */
.panel.wide { width: 1664px; height: 360px; }
.panel.wide img { width: 1616px; height: 312px; }
.pts.grid { left: 128px; top: 736px; width: 1664px; font-size: 24px; display: grid; grid-template-columns: 1fr 1fr; column-gap: 80px; row-gap: 12px; }
.pts.grid li { margin-bottom: 0; }

/* two visuals: two panels side by side, each with its own takeaways underneath */
.pair { position: absolute; left: 128px; top: 344px; width: 1664px; display: grid; grid-template-columns: 1fr 1fr; column-gap: 48px; }
.pcol { display: flex; flex-direction: column; }
.ppanel { height: 380px; background: var(--white); border: 2px solid var(--line); display: flex; align-items: center; justify-content: center; }
.ppanel img { width: 760px; height: 332px; object-fit: contain; }
.pcol ul { font-size: 24px; line-height: 1.3; color: var(--muted); padding-left: 28px; margin-top: 20px; list-style: square; }
.pcol li { margin-bottom: 10px; }
.pcol li::marker { color: var(--rust); }
.pcol b { color: var(--ink); font-weight: 700; }

/* tables */
.tbl { position: absolute; left: 128px; top: 344px; width: 1664px; font-size: 24px; line-height: 1.25; color: var(--ink); border-collapse: collapse; }
.tbl th { background: var(--ink); color: var(--paper); font-weight: 600; text-align: left; padding: 12px 20px; }
.tbl td { padding: 10px 20px; border-bottom: 2px solid var(--line); }
.tbl td:first-child { font-weight: 700; }
.tbl .r { text-align: right; }

/* key figures: open stats, no boxes. Hairline column dividers; a dot-matrix rule in the company colour under each value */
.tiles { position: absolute; left: 128px; top: 344px; width: 1664px; display: grid; grid-template-columns: 1fr 1fr 1fr; }
.tile { padding: 0 40px; border-left: 2px solid var(--line); }
.tile:first-child { padding-left: 0; border-left: none; }
.tile .kv { font-size: 64px; line-height: 1.1; font-weight: 800; letter-spacing: -1.5px; color: var(--ink); padding-bottom: 14px; border-bottom: 6px dotted var(--rust); }
.tile .kl { font-size: 24px; line-height: 1.25; color: var(--muted); margin-top: 12px; }
.tile.adidas .kv { border-bottom-color: var(--adidas); }
.tile.puma .kv { border-bottom-color: var(--puma); }
.tile.on .kv { border-bottom-color: var(--on); }
.tile.date .kv { border-bottom-color: var(--rust); }
.lede { position: absolute; left: 128px; top: 556px; width: 1664px; font-size: 28px; line-height: 1.3; color: var(--muted); }
.tbl.low { top: 660px; font-size: 26px; }

/* agenda */
.agenda { position: absolute; left: 128px; top: 344px; width: 1664px; display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: repeat(3, 176px); grid-auto-flow: column; column-gap: 72px; }
.ag { display: flex; gap: 32px; border-top: 2px solid var(--line); padding-top: 24px; }
.ag .num { font-family: 'Doto', 'Courier New', monospace; font-size: 64px; line-height: 1; font-weight: 900; color: var(--rust); width: 120px; }
.ag h3 { font-size: 36px; line-height: 1.15; font-weight: 700; color: var(--ink); }
.ag .desc { font-size: 26px; line-height: 1.3; color: var(--muted); margin-top: 6px; }

/* cover + closing */
.mega { position: absolute; left: 160px; width: 1600px; font-family: 'Doto', 'Courier New', monospace; font-weight: 900; line-height: 0.95; letter-spacing: -2px; color: var(--ink); text-align: center; }
.cover .mega { top: 236px; font-size: 168px; }
.closing .mega { top: 170px; font-size: 300px; }
.chip { position: absolute; left: 160px; width: 1600px; text-align: center; }
.chip span { font-size: 30px; line-height: 1.4; font-weight: 600; color: var(--ink); background: var(--paper); padding: 6px 20px; }
.cover .chip { top: 588px; }
.closing .chip { top: 500px; }
/* on the halftone the figures sit in paper chips, the same idiom as the subtitle chip */
.hero .tiles { top: 772px; grid-template-columns: repeat(4, 1fr); column-gap: 24px; }
.hero .tile { padding: 0; border-left: none; display: flex; flex-direction: column; align-items: flex-start; }
.hero .tile .kv { font-size: 44px; background: var(--paper); padding: 4px 16px 8px; }
.hero .tile .kl { color: var(--ink); background: var(--paper); padding: 2px 16px; margin-top: 8px; }
.closing .tiles { left: 432px; width: 1056px; grid-template-columns: 1fr 1fr; column-gap: 32px; }

/* footer band: source left, page number right */
.foot { position: absolute; left: 128px; top: 992px; width: 1664px; display: flex; justify-content: space-between; }
.foot p { font-size: 24px; line-height: 30px; color: var(--muted); }
.foot .pg { font-weight: 700; color: var(--rust); }
.hero .foot p { color: var(--ink); }

/* motion */
.rise { animation: rise 650ms cubic-bezier(.2, .7, .2, 1) both; animation-delay: calc(var(--i, 0) * 110ms); }
@keyframes rise { from { opacity: 0; transform: translateY(24px); } }
@keyframes bgin { from { opacity: 0; } }
"""

def corner(sid):
    k = sid[:3]
    return (f'<svg class="corner" aria-label="Dot-matrix corner motif" width="320" height="320" viewBox="0 0 320 320" xmlns="http://www.w3.org/2000/svg"><defs>'
            f'<pattern id="{k}-1" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="9" cy="9" r="2" fill="#E45AA9"/></pattern>'
            f'<pattern id="{k}-2" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="9" cy="9" r="4.5" fill="#EE4B1F"/></pattern>'
            f'<pattern id="{k}-3" width="18" height="18" patternUnits="userSpaceOnUse"><circle cx="9" cy="9" r="7.6" fill="#EE4B1F"/></pattern></defs>'
            f'<circle cx="320" cy="0" r="302" fill="url(#{k}-1)"/><circle cx="320" cy="0" r="204" fill="url(#{k}-2)"/><circle cx="320" cy="0" r="116" fill="url(#{k}-3)"/></svg>')

def halftone(k, cy, rot, label):
    return (f'<svg class="bg" aria-label="{label}" width="1920" height="1080" viewBox="0 0 1920 1080" xmlns="http://www.w3.org/2000/svg"><defs>'
            f'<pattern id="{k}-pk" width="12" height="12" patternUnits="userSpaceOnUse"><circle cx="6" cy="6" r="1.8" fill="#E45AA9"/></pattern>'
            f'<pattern id="{k}-a1" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="3.5" fill="#FF9F24"/></pattern>'
            f'<pattern id="{k}-a2" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="7" fill="#FFA62A"/></pattern>'
            f'<pattern id="{k}-a3" width="24" height="24" patternUnits="userSpaceOnUse"><circle cx="12" cy="12" r="10.5" fill="#FFB035"/></pattern></defs>'
            f'<rect width="1920" height="1080" fill="#EE4B1F"/><rect width="1920" height="1080" fill="url(#{k}-pk)" opacity="0.6"/>'
            f'<g transform="rotate({rot} 960 {cy})">'
            f'<ellipse cx="960" cy="{cy}" rx="1120" ry="470" fill="url(#{k}-a1)"/><ellipse cx="960" cy="{cy}" rx="930" ry="370" fill="url(#{k}-a2)"/>'
            f'<ellipse cx="960" cy="{cy}" rx="760" ry="285" fill="url(#{k}-a3)"/><ellipse cx="960" cy="{cy}" rx="620" ry="215" fill="#EE4B1F"/>'
            f'<ellipse cx="960" cy="{cy}" rx="620" ry="215" fill="url(#{k}-pk)" opacity="0.6"/>'
            f'<ellipse cx="960" cy="{cy}" rx="845" ry="328" fill="none" stroke="#FFE0A6" stroke-width="4" stroke-linecap="round" stroke-dasharray="0.1 14"/>'
            f'<ellipse cx="960" cy="{cy}" rx="1025" ry="420" fill="none" stroke="#FFE0A6" stroke-width="4" stroke-linecap="round" stroke-dasharray="0.1 14"/></g></svg>')

def head(s):
    d = f'<p class="desc-box rise" style="--i:2">{esc(s["desc"])}</p>\n' if s.get('desc') else ''
    return f'<p class="eyebrow rise">{esc(s["eyebrow"])}</p>\n<h2 class="title rise" style="--i:1">{esc(s["title"])}</h2>\n' + d

def foot(n, src=''):
    return f'<div class="foot"><p>{esc(src)}</p><p class="pg">{n:02d} / NN</p></div>\n'

def li(b):
    return f'<li><b>{esc(b[0])}</b> {esc(b[1])}</li>' if isinstance(b, tuple) else f'<li>{esc(b)}</li>'

def ul(items, cls='pts'):
    return f'<ul class="{cls} rise" style="--i:3">' + ''.join(li(b) for b in items) + '</ul>\n'

def table(t, cls='tbl'):
    import re
    right = [i > 0 and all(re.fullmatch(r'[\d.,−\-%x€$ ]+', r[i]) for r in t['rows']) for i in range(len(t['header']))]
    cl = lambda i: ' class="r"' if right[i] else ''
    h = '<tr>' + ''.join(f'<th{cl(i)}>{esc(c)}</th>' for i, c in enumerate(t['header'])) + '</tr>'
    rows = ''.join('<tr>' + ''.join(f'<td{cl(i)}>{esc(c)}</td>' for i, c in enumerate(r)) + '</tr>' for r in t['rows'])
    return f'<table class="{cls} rise" style="--i:2">{h}{rows}</table>\n'

def tiles(kpis, classes):
    return '<div class="tiles">' + ''.join(
        f'<div class="tile {c} rise" style="--i:{2 + i}"><p class="kv">{esc(k["value"])}</p><p class="kl">{esc(k["label"])}</p></div>'
        for i, (k, c) in enumerate(zip(kpis, classes))) + '</div>\n'

slides = {}
s = S['cover']
slides['cover'] = (f'<section id="cover" class="hero cover" data-transition="fade">\n{halftone("cv", 430, -12, "Halftone running-track pattern on orange")}\n'
    '<h1 class="mega rise">VALUING<br>THE RACE*</h1>\n'
    f'<p class="chip rise" style="--i:1"><span>{esc('[Subtitle: one line]')}</span></p>\n'
    + tiles(s['kpis'], ['adidas', 'puma', 'on', 'date'])
    + '<div class="foot"><p></p><p>[Presentation date]</p></div>\n'
    '<aside>Layout 1, cover. Title in Doto (rasterised for PowerPoint), subtitle chip, four key figures in paper chips with a company-colour dotted rule under each value. No page number.</aside>\n</section>\n')

s = S['agenda']
items = ''.join(f'<div class="ag rise" style="--i:{2 + i}"><p class="num">{i + 1:02d}</p><div><h3>{esc(b.split(": ")[0])}</h3><p class="desc">{esc(b.split(": ", 1)[1])}</p></div></div>'
                for i, b in enumerate(s['bullets']))
slides['agenda'] = f'<section id="agenda">\n{corner("agenda")}\n{head(s)}<div class="agenda">{items}</div>\n{foot(2)}<aside>Layout 2, agenda. Six sections, column-first: 01–03 left, 04–06 right. Each bullet splits at the colon into a heading and a description.</aside>\n</section>\n'

s = S['revenue-growth']
slides['chart'] = (f'<section id="chart">\n{corner("chart")}\n{head(s)}'
    '<div class="panel rise" style="--i:2"><img src="/_blob/68081bf18d91b0ccecb64be25030774f" alt="Example chart PNG (any figure from the chart book)"></div>\n'
    + ul(s['bullets']) + foot(7, s['source'])
    + '<aside>Layout 3, chart + takeaways (14 slides). White panel with a 2px line border holds the transparent chart PNG, fitted inside 24px padding and centred. 3–4 takeaways on the right, each a bold lead plus one or two supporting lines: a single visual carries more text.</aside>\n</section>\n')

col = lambda src, alt, i: (f'<div class="pcol rise" style="--i:{i}"><div class="ppanel"><img src="{src}" alt="{alt}"></div>'
                             '<ul>' + ''.join(li(b) for b in B2) + '</ul></div>')
slides['pair'] = (f'<section id="pair">\n{corner("pair")}\n{head(S["revenue-growth"])}'
    '<div class="pair">' + col('/_blob/68081bf18d91b0ccecb64be25030774f', 'Example chart PNG, left', 2) + col('/_blob/857fb9ede87a072d80d7e2d4032e732a', 'Example chart PNG, right', 3) + '</div>\n'
    + foot(8, SRC)
    + '<aside>Layout 3b, two visuals. Two equal panels side by side, each with two takeaways (bold lead + support) underneath. Use when two charts make one point together; never more than two visuals on a slide.</aside>\n</section>\n')

s = S['dcf-sensitivity']
slides['wide'] = (f'<section id="wide">\n{corner("wide")}\n{head(s)}'
    '<div class="panel wide rise" style="--i:2"><img src="/_blob/857fb9ede87a072d80d7e2d4032e732a" alt="Example very wide chart PNG"></div>\n'
    + ul(s['bullets'], 'pts grid') + foot(19, s['source'])
    + '<aside>Layout 4, very wide chart (PNG aspect ratio 3 or more: fig03_a, fig09). Full-width panel, four takeaways (bold lead + support) in a 2 x 2 grid underneath.</aside>\n</section>\n')

s = S['pestle-swot']
slides['table'] = (f'<section id="table">\n{corner("table")}\n{head(s)}' + table(s['table']) + foot(5, s['source'])
    + '<aside>Layout 5, table (PESTLE/SWOT 7x4, adjustments 9x4, forecast 7x4). Ink header row, line rules between rows, first column bold, numeric columns right-aligned. Shrink the type, never the band, for the 9-row table.</aside>\n</section>\n')

s = S['conclusion']
slides['conclusion'] = (f'<section id="conclusion">\n{corner("conclusion")}\n{head(s)}' + tiles(s['kpis'], ['adidas', 'puma', 'on'])
    + f'<p class="lede rise" style="--i:5">{esc(s["bullets"][1])}. {esc(s["bullets"][2])}.</p>\n' + table(s['table'], 'tbl low') + foot(22, s['source'])
    + '<aside>Layout 6, conclusion. Three key figures (open stats: hairline dividers, company-colour dotted rule under each value), a two-line lede, then the three-row value table.</aside>\n</section>\n')

s = S['closing']
slides['closing'] = (f'<section id="closing" class="hero closing">\n{halftone("cl", 420, 10, "Halftone running-track pattern on orange")}\n'
    '<h1 class="mega rise">Q&amp;A*</h1>\n'
    f'<p class="chip rise" style="--i:1"><span>{esc(s["title"])}</span></p>\n'
    + tiles(s['kpis'], ['date', 'date'])
    + '<div class="foot"><p></p><p>[Team names]</p></div>\n'
    '<aside>Layout 7, closing / Q&amp;A. Doto Q&amp;A, chip, two key figures in paper chips, centred.</aside>\n</section>\n')

(P / 'deck.css').write_text(CSS)
for k, v in slides.items():
    (P / 'slides' / f'{k}.html').write_text(v)
idx = json.loads((P / 'deck.json').read_text()) if (P / 'deck.json').exists() else {}
idx.update({'title': 'Sportswear Valuation — Slide Template', 'cover': 'cover',
            'order': ['cover', 'agenda', 'chart', 'pair', 'wide', 'table', 'conclusion', 'closing'],
            'sections': {'s1': {'description': 'Halftone cover with KPI tiles.', 'start': 'cover'},
                         's2': {'description': 'Content layouts: agenda, one chart + takeaways, two charts, wide chart, table, conclusion.', 'start': 'agenda'},
                         's3': {'description': 'Closing Q&A slide.', 'start': 'closing'}}})
(P / 'deck.json').write_text(json.dumps(idx, ensure_ascii=False, separators=(',', ':')))
print(sorted(p.name for p in (P / 'slides').iterdir()))
