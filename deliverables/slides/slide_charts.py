#!/usr/bin/env python3
"""Chart slides in the "Valuing the race" deck style (adidas · PUMA · On).

Each chart function returns ONE slide: a <section> string in the Slides artifact
format (1920x1080 canvas, shared rules in the deck's project/deck.css). Shapes
are drawn in an <svg>; every label is a <p> pinned over it, because text inside
an svg does not render in the deck.

Design rules the functions already apply:
  * Company colours are fixed: adidas ink #16120F, PUMA orange #EE4B1F, On amber #FFA62A.
    Anything else (peers, regions) is grey, or orange when highlighted.
  * Gridlines and reference lines are DOTTED (round caps), echoing the halftone cover.
    Reference lines (WACC, median, share price) are dotted ink and labelled with their value.
  * Halftone dot fills mark emphasis: area under one line, halos behind scatter points.
  * Every value that colour encodes is also written as text (signs on waterfall steps,
    values in heatmap cells, legend percentages).

Use from the main agent:
    import sys; sys.path.insert(0, 'deliverables/slides')
    from slide_charts import line, pct
    html = line('rev_index', '03 · Financial analysis', 'Revenue indexed to FY21',
                cats=[...], series={'adidas': [...], 'PUMA': [...], 'On': [...]},
                ticks=[...], fmt=lambda v: f'{v:.0f}', source='Source: model, COMPARE_EUR')
    (deck / 'project/slides/rev_index.html').write_text(html)
then add the id to project/deck.json "order" and publish both files.

Every number passed in must come from model/ or data/facts.csv (CLAUDE.md truth protocol).
Running `python slide_charts.py <deck_root>` rewrites the template slides with ILLUSTRATIVE data.
"""
import html
import math
import re
import sys
from pathlib import Path

INK, ORANGE, AMBER, PINK = '#16120F', '#EE4B1F', '#FFA62A', '#E45AA9'
PAPER, MUTED, LINE, GREY = '#FAF8F5', '#5E554E', '#E4DED7', '#BDB4AB'
SERIES = {'adidas': INK, 'PUMA': ORANGE, 'On': AMBER}
CYCLE = [INK, ORANGE, AMBER, PINK, GREY]
SEQ = ['#FDF0EA', '#F9CDB9', '#F4A283', '#EE6B42', '#C2380F']  # light -> dark; paper text only on the last
FULL, SPLIT = 1664, 1064
MAX_PINNED = 24  # the deck drops a <div> holding more pinned children than this


def pct(v, dec=0):
    return num(v, dec, suf='%')


def num(v, dec=0, pre='', suf=''):
    return ('−' if v < 0 else '') + pre + f'{abs(v):,.{dec}f}' + suf


def color(name, j):
    return SERIES.get(name, CYCLE[j % len(CYCLE)])


def esc(s):
    return html.escape(str(s))


def scale(d0, d1, r0, r1):
    return lambda v: r0 + (v - d0) * (r1 - r0) / (d1 - d0)


def dots(x1, y1, x2, y2, col=LINE, w=4, gap=12):
    return (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" '
            f'stroke-width="{w}" stroke-linecap="round" stroke-dasharray="0.1 {gap}"/>')


def solid(x1, y1, x2, y2, col=INK, w=3):
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{col}" stroke-width="{w}"/>'


def halftone(pid, col, r=4.0, step=14):
    return (f'<pattern id="{pid}" width="{step}" height="{step}" patternUnits="userSpaceOnUse">'
            f'<circle cx="{step / 2}" cy="{step / 2}" r="{r}" fill="{col}"/></pattern>')


def lab(x, y, w, text, align='center', cls='t', col=None):
    st = f'left:{x:.0f}px;top:{y:.0f}px;width:{w:.0f}px;text-align:{align}'
    return f'<p class="{cls}" style="{st}{";color:" + col if col else ""}">{esc(text)}</p>'


def refw(text):  # width of a reference-line pill, about 0.55em per character at 24px
    return 14 * len(text) + 28


def plot(w, h, aria, body, labels, defs=''):
    assert len(labels) + 1 <= MAX_PINNED, f'{len(labels)} labels in one chart: split it'
    svg = (f'<svg aria-label="{esc(aria)}" width="{w:.0f}" height="{h:.0f}" viewBox="0 0 {w:.0f} {h:.0f}" '
           f'xmlns="http://www.w3.org/2000/svg">{"<defs>" + defs + "</defs>" if defs else ""}{"".join(body)}</svg>')
    return f'<div class="plot" style="width:{w:.0f}px;height:{h:.0f}px">{svg}{"".join(labels)}</div>'


def corner(sid):
    p = [halftone(f'{sid}-k{i}', c, r, 20) for i, (c, r) in enumerate([(PINK, 2.2), (ORANGE, 5), (ORANGE, 8.5)])]
    rings = ''.join(f'<circle cx="360" cy="0" r="{r}" fill="url(#{sid}-k{i})"/>' for i, r in enumerate([340, 230, 130]))
    return (f'<svg class="corner" aria-label="" width="360" height="360" viewBox="0 0 360 360" '
            f'xmlns="http://www.w3.org/2000/svg"><defs>{"".join(p)}</defs>{rings}</svg>')


def slide(sid, eyebrow, title, body, source, notes='', points=None):
    assert re.fullmatch(r'[A-Za-z0-9_-]{1,64}', sid), sid
    if points:
        lis = ''.join(f'<li>{esc(p)}</li>' for p in points)
        body = (f'<div class="split"><div class="rise" style="--i:2"><ul class="points">{lis}</ul></div>'
                f'<div class="rise" style="--i:3">{body}</div></div>')
    else:
        body = f'<div class="chartwrap rise" style="--i:2">{body}</div>'
    out = (f'<section id="{sid}">\n{corner(sid)}\n<p class="eyebrow rise">{esc(eyebrow)}</p>\n'
           f'<h2 class="title rise" style="--i:1">{esc(title)}</h2>\n{body}\n'
           f'<div class="foot"><p class="ft">{esc(source)}</p><p class="pg"></p></div>\n'
           + (f'<aside>{esc(notes)}</aside>\n' if notes else '') + '</section>\n')
    assert '<text' not in out
    return out


def legend(names, extra=''):
    keys = ''.join(f'<div class="key"><div class="sw" style="background:{color(n, j)}"></div><p>{esc(n)}</p></div>'
                   for j, n in enumerate(names))
    return f'<div class="legend">{keys}{extra}</div>'


def _yaxis(ticks, y, x0, x1, fmt, gutter):
    body, labels = [], []
    for t in ticks:
        if t != ticks[0] and t != 0:
            body.append(dots(x0, y(t), x1, y(t)))
        labels.append(lab(0, y(t) - 15, gutter - 20, fmt(t), 'right'))
    return body, labels


# ---------------------------------------------------------------- chart types

def bars(sid, eyebrow, title, cats, series, ticks, fmt=str, ref=None, points=None, source='', notes=''):
    """Grouped columns (companies x years). ref=('WACC', 8.5) draws a dotted hurdle line."""
    W, H = (SPLIT if points else FULL), 500
    gl, top, bot = 96, 16, H - 56
    y = scale(min(ticks[0], 0), ticks[-1], bot, top)
    body, labels = _yaxis(ticks, y, gl, W, fmt, gl)
    n, k = len(cats), len(series)
    gw = (W - gl) / n
    bw = min(56, (gw - 48) / k - 8)
    inner = k * bw + (k - 1) * 8
    for i, c in enumerate(cats):
        x0 = gl + i * gw + (gw - inner) / 2
        for j, (name, vals) in enumerate(series.items()):
            a, b = sorted((y(0), y(vals[i])))
            body.append(f'<rect x="{x0 + j * (bw + 8):.1f}" y="{a:.1f}" width="{bw:.1f}" '
                        f'height="{max(b - a, 2):.1f}" fill="{color(name, j)}"/>')
        labels.append(lab(gl + i * gw, H - 40, gw, c))
    body.append(solid(gl, y(0), W, y(0)))
    if ref:
        body.append(dots(gl, y(ref[1]), W, y(ref[1]), INK, 6, 14))
    key = (f'<div class="key"><div class="rl"></div><p>{esc(ref[0])} {esc(fmt(ref[1]))}</p></div>') if ref else ''
    return slide(sid, eyebrow, title, legend(series, key) + plot(W, H, title, body, labels), source, notes, points)


def line(sid, eyebrow, title, cats, series, ticks, fmt=str, area=None, points=None, source='', notes=''):
    """Trend lines with direct end labels. area='On' fills under that series with halftone dots."""
    W, H = (SPLIT if points else FULL), 560
    gl, gr, top, bot = 96, 230, 24, H - 56
    y = scale(ticks[0], ticks[-1], bot, top)
    n = len(cats)
    xs = [gl + 40 + i * (W - gl - gr - 80) / (n - 1) for i in range(n)]
    body, labels = _yaxis(ticks, y, gl, W - gr + 40, fmt, gl)
    defs = ''
    if area:
        defs = halftone(f'{sid}-ht', color(area, list(series).index(area)), 3.2, 12)
        pts = ' '.join(f'L{x:.1f},{y(v):.1f}' for x, v in zip(xs, series[area]))
        body.append(f'<path d="M{xs[0]:.1f},{bot} {pts} L{xs[-1]:.1f},{bot} Z" fill="url(#{sid}-ht)" opacity="0.55"/>')
    body.append(solid(gl, bot, W - gr + 40, bot))
    ends = []
    for j, (name, vals) in enumerate(series.items()):
        c = color(name, j)
        body.append(f'<polyline points="{" ".join(f"{x:.1f},{y(v):.1f}" for x, v in zip(xs, vals))}" fill="none" '
                    f'stroke="{c}" stroke-width="6" stroke-linejoin="round" stroke-linecap="round"/>')
        body += [f'<circle cx="{x:.1f}" cy="{y(v):.1f}" r="7" fill="{PAPER}" stroke="{c}" stroke-width="4"/>'
                 for x, v in zip(xs[:-1], vals[:-1])]
        body.append(f'<circle cx="{xs[-1]:.1f}" cy="{y(vals[-1]):.1f}" r="12" fill="{c}"/>')
        ends.append([y(vals[-1]), name, vals[-1]])
    ends.sort()
    for i in range(1, len(ends)):  # keep end labels from overlapping
        ends[i][0] = max(ends[i][0], ends[i - 1][0] + 34)
    labels += [lab(xs[-1] + 26, yy - 15, gr - 40, f'{name} {fmt(v)}', 'left', 't v') for yy, name, v in ends]
    labels += [lab(x - 70, H - 40, 140, c) for x, c in zip(xs, cats)]
    return slide(sid, eyebrow, title, plot(W, H, title, body, labels, defs), source, notes, points)


def hbar(sid, eyebrow, title, rows, fmt=str, ref=None, highlight=(), points=None, source='', notes=''):
    """Ranked horizontal bars (e.g. peer EV/EBITDA). Highlighted names are orange, the rest grey."""
    W = SPLIT if points else FULL
    RH, BH, NAMEW, TOP = 64, 40, 300, 48
    PW, H = W - NAMEW - 24, TOP + len(rows) * RH
    x = scale(0, max(v for _, v in rows) * 1.12, 0, PW - 110)
    body, labels = [], []
    for i, (name, v) in enumerate(rows):
        yc = TOP + i * RH + RH / 2
        body.append(f'<rect x="0" y="{yc - BH / 2:.1f}" width="{x(v):.1f}" height="{BH}" '
                    f'fill="{ORANGE if name in highlight else GREY}"/>')
        labels.append(lab(x(v) + 12, yc - 15, 100, fmt(v), 'left', 't v'))
    body.append(solid(0, TOP - 8, 0, H))
    if ref:
        body.append(dots(x(ref[1]), TOP - 8, x(ref[1]), H, INK, 6, 14))
        t = f'{ref[0]} {fmt(ref[1])}'
        labels.append(lab(x(ref[1]) - refw(t) / 2, 0, refw(t), t, 'center', 't v ref'))
    names = ''.join(f'<p style="height:{RH}px;line-height:{RH}px">{esc(n)}</p>' for n, _ in rows)
    body_html = (f'<div class="hrow"><div class="names" style="width:{NAMEW}px;padding-top:{TOP}px">{names}</div>'
                 f'{plot(PW, H, title, body, labels)}</div>')
    return slide(sid, eyebrow, title, body_html, source, notes, points)


def waterfall(sid, eyebrow, title, steps, fmt=str, points=None, source='', notes=''):
    """Bridge chart. steps = [(label, value, is_total)]: totals ink, increases amber, decreases orange."""
    W, H = (SPLIT if points else FULL), 560
    top, bot = 56, H - 96
    spans, run = [], 0
    for _, v, tot in steps:
        a, b = (0, v) if tot else (run, run + v)
        run = b
        spans.append((a, b))
    ends = [e for s in spans for e in s] + [0]
    y = scale(min(ends), max(ends), bot, top)
    gw = W / len(steps)
    bw = min(140, gw * 0.56)
    body, labels = [], []
    for i, ((name, v, tot), (a, b)) in enumerate(zip(steps, spans)):
        cx = gw * i + gw / 2
        y0, y1 = sorted((y(a), y(b)))
        fill = INK if tot else (AMBER if v >= 0 else ORANGE)
        body.append(f'<rect x="{cx - bw / 2:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{max(y1 - y0, 2):.1f}" fill="{fill}"/>')
        if i + 1 < len(steps):
            body.append(dots(cx + bw / 2, y(b), cx + gw - bw / 2, y(b), INK, 4, 10))
        text = fmt(v) if tot else ('+' if v >= 0 else '−') + fmt(abs(v))
        labels.append(lab(cx - gw / 2, y0 - 40, gw, text, 'center', 't v'))
        labels.append(lab(cx - gw / 2 + 8, bot + 16, gw - 16, name))
    body.append(solid(0, y(0), W, y(0)))
    return slide(sid, eyebrow, title, plot(W, H, title, body, labels), source, notes, points)


def football(sid, eyebrow, title, rows, price, ticks, fmt=str, price_label='Share price', points=None,
             source='', notes=''):
    """Valuation ranges by method. rows = [(method, low, high, point_or_None)]; dotted line = share price."""
    W = SPLIT if points else FULL
    NAMEW, RH, BH, TOP = 360, 72, 36, 64
    PW, n = W - NAMEW - 24, len(rows)
    H = TOP + n * RH + 56
    x = scale(ticks[0], ticks[-1], 130, PW - 130)
    body, labels = [], []
    for t in ticks:
        body.append(dots(x(t), TOP - 8, x(t), TOP + n * RH))
        labels.append(lab(x(t) - 60, H - 40, 120, fmt(t)))
    for i, (name, lo, hi, pt) in enumerate(rows):
        yc = TOP + i * RH + RH / 2
        body.append(f'<rect x="{x(lo):.1f}" y="{yc - BH / 2:.1f}" width="{x(hi) - x(lo):.1f}" height="{BH}" fill="{ORANGE}"/>')
        if pt is not None:
            body.append(f'<circle cx="{x(pt):.1f}" cy="{yc:.1f}" r="12" fill="{INK}" stroke="{PAPER}" stroke-width="4"/>')
        labels.append(lab(x(lo) - 132, yc - 15, 120, fmt(lo), 'right'))
        labels.append(lab(x(hi) + 12, yc - 15, 120, fmt(hi), 'left'))
    body.append(dots(x(price), TOP - 12, x(price), TOP + n * RH, INK, 6, 14))
    t = f'{price_label} {fmt(price)}'
    labels.append(lab(x(price) - refw(t) / 2, 8, refw(t), t, 'center', 't v ref'))
    names = ''.join(f'<p style="height:{RH}px;line-height:{RH}px">{esc(r[0])}</p>' for r in rows)
    body_html = (f'<div class="hrow"><div class="names" style="width:{NAMEW}px;padding-top:{TOP}px">{names}</div>'
                 f'{plot(PW, H, title, body, labels)}</div>'
                 f'<p class="axt">Bars: value range per method · dot: point estimate · dotted line: {esc(price_label.lower())}</p>')
    return slide(sid, eyebrow, title, body_html, source, notes, points)


def heatmap(sid, eyebrow, title, row_label, col_label, rows, cols, matrix, base, fmt=str, rfmt=str, cfmt=str,
            points=None, source='', notes=''):
    """Sensitivity grid (e.g. value per share for WACC x g). base=(i, j) is outlined in ink."""
    W = SPLIT if points else FULL
    flat = [v for r in matrix for v in r]
    lo, hi = min(flat), max(flat)
    cells = [f'<p class="hd">{esc(row_label)} ↓ {esc(col_label)} →</p>']
    cells += [f'<p class="hd">{esc(cfmt(c))}</p>' for c in cols]
    for i, r in enumerate(rows):
        cells.append(f'<p class="hd">{esc(rfmt(r))}</p>')
        for j, v in enumerate(matrix[i]):
            b = min(4, int((v - lo) / ((hi - lo) or 1) * 5))
            edge = INK if (i, j) == tuple(base) else SEQ[b]
            weight = ';font-weight:800' if (i, j) == tuple(base) else ''
            cells.append(f'<p class="c" style="background:{SEQ[b]};color:{PAPER if b == 4 else INK};'
                         f'border-color:{edge}{weight}">{esc(fmt(v))}</p>')
    grid = (f'<div class="hm" style="width:{W}px;grid-template-columns:{" ".join(["220px"] + ["1fr"] * len(cols))}">'
            f'{"".join(cells)}</div><p class="axt">Darker = higher value · outlined, bold: base case</p>')
    return slide(sid, eyebrow, title, grid, source, notes, points)


def scatter(sid, eyebrow, title, pts, xticks, yticks, xlabel, ylabel, xfmt=str, yfmt=str, fit=False,
            points=None, source='', notes=''):
    """Peer positioning. pts = [(label, x, y)]; company names take their colour, others grey. fit=True adds a dotted OLS line."""
    W, H = (SPLIT if points else FULL), 500
    gl, gb, top, right = 96, 56, 16, 220
    x = scale(xticks[0], xticks[-1], gl + 24, W - right)
    y = scale(yticks[0], yticks[-1], H - gb, top)
    body, labels = _yaxis(yticks, y, gl, W - right + 40, yfmt, gl)
    for t in xticks[1:]:
        body.append(dots(x(t), top, x(t), H - gb))
    labels += [lab(x(t) - 60, H - 40, 120, xfmt(t)) for t in xticks]
    body += [solid(gl, H - gb, W - right + 40, H - gb), solid(gl, top, gl, H - gb)]
    cols = {lbl: SERIES.get(lbl, GREY) for lbl, _, _ in pts}
    defs = ''.join(halftone(f'{sid}-h{k}', c, 3, 10) for k, c in enumerate(dict.fromkeys(cols.values())))
    hid = {c: k for k, c in enumerate(dict.fromkeys(cols.values()))}
    if fit and len(pts) > 2:
        xs, ys = [p[1] for p in pts], [p[2] for p in pts]
        mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
        slope = sum((a - mx) * (b - my) for a, b in zip(xs, ys)) / sum((a - mx) ** 2 for a in xs)
        f = lambda v: my + slope * (v - mx)
        body.append(dots(x(xticks[0]), y(f(xticks[0])), x(xticks[-1]), y(f(xticks[-1])), INK, 5, 12))
        labels.append(lab(x(xticks[-1]) + 16, y(f(xticks[-1])) - 15, right - 40, 'Trend', 'left', 't v'))
    for lbl, px, py in pts:
        c = cols[lbl]
        body.append(f'<circle cx="{x(px):.1f}" cy="{y(py):.1f}" r="30" fill="url(#{sid}-h{hid[c]})"/>')
        body.append(f'<circle cx="{x(px):.1f}" cy="{y(py):.1f}" r="12" fill="{c}" stroke="{PAPER}" stroke-width="3"/>')
        labels.append(lab(x(px) + 22, y(py) - 15, 200, lbl, 'left', 't v'))
    body_html = (f'<p class="axt">{esc(ylabel)} ↑</p>{plot(W, H, title, body, labels, defs)}'
                 f'<p class="axt" style="text-align:right">{esc(xlabel)} →</p>')
    return slide(sid, eyebrow, title, body_html, source, notes, points)


def donut(sid, eyebrow, title, segs, center, center_label, fmt=pct, points=None, source='', notes=''):
    """Mix chart. segs = [(label, value)], at most five; the legend prints each share."""
    assert len(segs) <= 5, 'five segments at most: group the rest as Other'
    D, r, sw = 520, 190, 72
    C, total, start = 2 * math.pi * r, sum(v for _, v in segs), 0.0
    body = [f'<circle cx="{D / 2}" cy="{D / 2}" r="{r + 56}" fill="none" stroke="{LINE}" stroke-width="5" '
            f'stroke-linecap="round" stroke-dasharray="0.1 13"/>']
    for j, (name, v) in enumerate(segs):
        L = v / total * C
        body.append(f'<circle cx="{D / 2}" cy="{D / 2}" r="{r}" fill="none" stroke="{color(name, j)}" '
                    f'stroke-width="{sw}" stroke-dasharray="{max(L - 6, 1):.1f} {C:.1f}" '
                    f'stroke-dashoffset="{-start:.1f}" transform="rotate(-90 {D / 2} {D / 2})"/>')
        start += L
    labels = [lab(60, D / 2 - 56, D - 120, center, 'center', 't big'), lab(60, D / 2 + 28, D - 120, center_label)]
    rows = ''.join(f'<div class="dlr"><div class="sw" style="background:{color(n, j)}"></div>'
                   f'<p class="dn">{esc(n)}</p><p class="dv">{esc(fmt(v / total * 100))}</p></div>'
                   for j, (n, v) in enumerate(segs))
    body_html = f'<div class="donutrow">{plot(D, D, title, body, labels)}<div class="dl">{rows}</div></div>'
    return slide(sid, eyebrow, title, body_html, source, notes, points)


# ---------------------------------------------------------------- template deck (illustrative data only)

def demo():
    ill = 'ILLUSTRATIVE DATA: replace with model/ output before use'
    note = 'Template generated by deliverables/slides/slide_charts.py. Every number here is made up; regenerate with real model values.'
    yrs = ['FY21', 'FY22', 'FY23', 'FY24', 'FY25']
    tp = ['[Takeaway one]', '[Takeaway two, with the number that proves it]', '[What it means for the forecast]']
    idx = lambda v: f'{v:.0f}'
    eur = lambda v: f'€{v:.0f}'
    return {
        'chart': bars('chart', 'Chart · grouped columns', '[Returns against the hurdle rate]', yrs,
                      {'adidas': [12, 4, -2, 8, 12], 'PUMA': [14, 11, 9, 8, 3], 'On': [10, 9, 13, 16, 18]},
                      [-5, 0, 5, 10, 15, 20], pct, ref=('Hurdle', 9), points=tp, source=ill, notes=note),
        'c_line': line('c_line', 'Chart · trend lines', '[Revenue indexed to the first year]', yrs,
                       {'adidas': [100, 110, 105, 115, 125], 'PUMA': [100, 120, 125, 130, 125], 'On': [100, 150, 200, 260, 320]},
                       [50, 100, 150, 200, 250, 300, 350], idx, area='On', points=tp, source=ill, notes=note),
        'c_hbar': hbar('c_hbar', 'Chart · ranked bars', '[Peer multiples, highest to lowest]',
                       [('Peer A', 24), ('On', 20), ('Peer B', 16), ('Peer C', 14), ('adidas', 12), ('PUMA', 8), ('Peer D', 6)],
                       lambda v: f'{v:.0f}x', ref=('Median', 14), highlight={'adidas', 'PUMA', 'On'},
                       points=tp, source=ill, notes=note),
        'c_waterfall': waterfall('c_waterfall', 'Chart · bridge', '[From enterprise value to equity value]',
                                 [('Enterprise value', 100, True), ('Net debt', -12, False), ('Lease liabilities', -8, False),
                                  ('Minorities', -3, False), ('Investments', 5, False), ('Equity value', 82, True)],
                                 idx, source=ill, notes=note),
        'c_football': football('c_football', 'Chart · valuation range', '[Where the methods put fair value]',
                               [('DCF, base case', 85, 125, 104), ('Gordon growth', 80, 115, 96), ('EV/EBITDA peers', 90, 135, 110),
                                ('P/E peers', 70, 120, 95), ('Analyst targets', 95, 140, None), ('52-week range', 75, 130, None)],
                               100, [60, 80, 100, 120, 140, 160], eur, source=ill, notes=note),
        'c_heatmap': heatmap('c_heatmap', 'Chart · sensitivity', '[Value per share: WACC against growth]', 'WACC', 'g',
                             [7.5, 8.0, 8.5, 9.0, 9.5], [1.0, 1.5, 2.0, 2.5, 3.0],
                             [[round(100 * 0.065 / (w / 100 - g / 100)) for g in [1.0, 1.5, 2.0, 2.5, 3.0]]
                              for w in [7.5, 8.0, 8.5, 9.0, 9.5]],
                             (2, 2), eur, lambda v: f'{v:.1f}%', lambda v: f'g {v:.1f}%', points=tp, source=ill, notes=note),
        'c_scatter': scatter('c_scatter', 'Chart · positioning', '[Multiple against growth]',
                             [('PUMA', 2, 6), ('adidas', 8, 12), ('Peer A', 12, 8), ('Peer B', 16, 16),
                              ('Peer C', 20, 12), ('Peer D', 24, 20), ('On', 27, 26)],
                             [0, 5, 10, 15, 20, 25, 30], [0, 5, 10, 15, 20, 25, 30], 'Revenue growth', 'EV/EBITDA',
                             lambda v: f'{v:.0f}%', lambda v: f'{v:.0f}x', fit=True, points=tp, source=ill, notes=note),
        'c_donut': donut('c_donut', 'Chart · mix', '[Where revenue comes from]',
                         [('Europe', 30), ('North America', 25), ('Greater China', 15), ('Latin America', 10), ('Other', 20)],
                         '€XX.Xbn', '[Year] revenue', points=tp, source=ill, notes=note),
    }


if __name__ == '__main__':
    out = Path(sys.argv[1]) / 'project' / 'slides'
    out.mkdir(parents=True, exist_ok=True)
    for sid, text in demo().items():
        (out / f'{sid}.html').write_text(text)
        print(sid, len(text.encode()), 'bytes')
