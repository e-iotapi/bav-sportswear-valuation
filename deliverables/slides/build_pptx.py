#!/usr/bin/env python3
"""Build deliverables/slides/Valuing_the_Race.pptx from content.json, to the slide design in
deliverables/slides/template/DESIGN_SPEC.md (boxes in inches on 13.333 x 7.5; fonts Barlow, Barlow Condensed,
Jersey 15, Doto). Schema: deliverables/slides/content_schema.md.

Run: .venv/bin/python deliverables/slides/build_pptx.py [content.json]

Text is measured with the installed font files (Pillow) and fitted to its box: type shrinks to the layout's
floor; anything still too long stops the build. Small chart-book figures are drawn natively (ROIC spread, cash conversion cycle,
football field, ROE, leverage, FCF, SPACE, WACC x g sensitivity) so their labels stay legible; the rest are the chart-book PNGs.
After saving, every shape is checked to lie inside the slide and every picture to keep its aspect ratio.
"""
import json
import sys
from pathlib import Path

from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION, XL_LEGEND_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PNG = ROOT / 'deliverables/charts/png'
ASSET = HERE / 'template/assets'
DATA = json.loads((ROOT / 'deliverables/charts/chart_data.json').read_text())
OUT = HERE / 'Valuing_the_Race.pptx'

PAPER, WHITE, INK, MUTED, RUST, LINE, CHIP = '#FAF8F5', '#FFFFFF', '#16120F', '#5E554E', '#B8390F', '#E4DED7', '#F2EEEA'
CO = {'adidas': '#16120F', 'PUMA': '#E0301E', 'On': '#C28A00', None: RUST}
SW, SH = 13.333, 7.5
MX, CW = 0.889, 11.556
BAND_Y, BAND_H = 2.389, 4.167
DOTS = MSO_LINE_DASH_STYLE.ROUND_DOT
RGB = lambda h: RGBColor.from_string(h.lstrip('#').upper())

FONTS = Path.home() / '.local/share/fonts'
# role -> (PowerPoint family, bold, italic, font file used for measuring)
F = {
    'body': ('Barlow', False, False, 'bav/Barlow-Regular.ttf'),
    'bold': ('Barlow', True, False, 'bav/Barlow-Bold.ttf'),
    'semi': ('Barlow', True, False, 'bav/Barlow-Bold.ttf'),  # Google Slides maps only base families
    'light': ('Barlow', False, False, 'bav/Barlow-Regular.ttf'),
    'lightit': ('Barlow', False, True, 'bav/Barlow-Regular.ttf'),
    'cond': ('Barlow Condensed', True, False, 'bav/BarlowCondensed-Bold.ttf'),
    'conds': ('Barlow Condensed', False, False, 'bav/BarlowCondensed-SemiBold.ttf'),
    'condx': ('Barlow Condensed', True, False, 'bav/BarlowCondensed-ExtraBold.ttf'),
    'doto': ('Doto', True, False, 'doto/Doto-Bold.ttf'),
    'title': ('Doto', True, False, 'doto/Doto-Bold.ttf'),
    'sub': ('Jersey 20', False, False, 'bav/Jersey20-Regular.ttf'),
}
_fonts = {}


def width_in(s, role, pt, spc=0):
    key = (role, round(pt * 4))
    if key not in _fonts:
        _fonts[key] = ImageFont.truetype(str(FONTS / F[role][3]), size=round(pt * 4))
    return _fonts[key].getlength(s) / 4 / 72 + spc * len(s) / 72


# ---------- measuring and fitting ----------
def lines_for(runs, w):
    """Lines a paragraph of [(text, role, pt)] runs needs when word-wrapped at width w (inches)."""
    n, cur = 1, 0.0
    for txt, role, pt in runs:
        for wd in txt.split():
            ww, sp = width_in(wd, role, pt), width_in(' ', role, pt)
            if cur and cur + sp + ww > w * 0.97:
                n, cur = n + 1, ww
            else:
                cur += (sp if cur else 0) + ww
    return n


def para_h(runs, w, spacing):
    return lines_for(runs, w) * max(p for _, _, p in runs) * spacing / 72


def fit(paras_fn, w, h, start, floor, spacing, gap_pt=0, what=''):
    """paras_fn(size) -> list of paragraphs of (text, role, pt). Largest size (0.5 pt steps) that fits w x h."""
    size = start
    while size >= floor - 1e-9:
        paras = paras_fn(size)
        if sum(para_h(p, w, spacing) for p in paras) + gap_pt * max(0, len(paras) - 1) / 72 <= h + 1e-6:
            return size
        size -= 0.5
    raise SystemExit(f'does not fit at the {floor} pt floor (shorten or split the slide): {what[:90]!r}')


# ---------- primitives ----------
def style(run, role, pt, color=INK, spc=None):
    fam, bold, italic, _ = F[role]
    f = run.font
    f.name, f.size, f.bold, f.italic, f.color.rgb = fam, Pt(pt), bold, italic, RGB(color)
    if spc:
        run._r.get_or_add_rPr().set('spc', str(int(spc * 100)))


def text(slide, x, y, w, h, paras, align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, spacing=1.2, gap_pt=0, name=None):
    """paras: list of paragraphs; a paragraph is a list of runs (text, role, pt, color[, letter-spacing pt])."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.auto_size = None
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, runs in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = Pt(max(r[2] for r in runs) * spacing)  # exact, like CSS line-height
        if i and gap_pt:
            p.space_before = Pt(gap_pt)
        for r in runs:
            run = p.add_run()
            run.text = r[0]
            style(run, r[1], r[2], r[3], r[4] if len(r) > 4 else None)
    return tb


def rect(slide, x, y, w, h, fill=None, line=None, lw=1.0, shape=MSO_SHAPE.RECTANGLE):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if fill:
        s.fill.solid()
        s.fill.fore_color.rgb = RGB(fill)
    else:
        s.fill.background()
    if line:
        s.line.color.rgb = RGB(line)
        s.line.width = Pt(lw)
    else:
        s.line.fill.background()
    s.shadow.inherit = False
    st = s._element.find(qn('p:style'))  # ONLYOFFICE draws the theme's effectRef shadow despite the empty effectLst
    if st is not None:
        s._element.remove(st)
    return s


def dot(slide, cx, cy, d, color):
    return rect(slide, cx - d / 2, cy - d / 2, d, d, color, shape=MSO_SHAPE.OVAL)


def _line(slide, x1, y1, x2, y2, color, pt, dash):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb, c.line.width = RGB(color), Pt(pt)
    if dash:
        c.line.dash_style = dash
    c.line._get_or_add_ln().set('cap', 'rnd')
    return c


def hline(slide, x, y, w, color, pt, dash=None):
    return _line(slide, x, y, x + w, y, color, pt, dash)


def vline(slide, x, y, h, color, pt, dash=None):
    return _line(slide, x, y, x, y + h, color, pt, dash)


def picture_fit(slide, path, x, y, w, h):
    iw, ih = Image.open(path).size
    k = min(w / iw, h / ih)
    pw, ph = iw * k, ih * k
    return slide.shapes.add_picture(str(path), Inches(x + (w - pw) / 2), Inches(y + (h - ph) / 2), Inches(pw), Inches(ph))


def bg(slide, color=PAPER):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGB(color)


# ---------- furniture ----------
class Deck:
    def __init__(self, content):
        self.meta, self.slides = content['meta'], content['slides']
        self.sections = self.meta['sections']
        self.total = len(self.slides)
        self.fig = 0


def tracker(slide, deck, cur):
    x, y = MX, 0.667
    for i in range(1, len(deck.sections) + 1):
        if cur and i == cur:
            r = rect(slide, x, y, 0.278, 0.097, RUST, shape=MSO_SHAPE.ROUNDED_RECTANGLE)
            r.adjustments[0] = 0.5
            x += 0.278 + 0.069
        else:
            dot(slide, x + 0.0485, y + 0.0485, 0.097, INK if cur and i < cur else LINE)
            x += 0.097 + 0.069


def lane(slide, n, total, flag=False):
    hline(slide, 0, 7.264, SW, LINE, 1)
    hline(slide, 0, 7.403, SW, LINE, 1)
    rect(slide, 0, 7.306, SW * n / total, 0.042, RUST)
    if flag:
        q = 0.056
        for r in range(3):
            for c in range(5):
                rect(slide, 13.0 + c * q, 7.25 + r * q, q, q, INK if (r + c) % 2 == 0 else PAPER)


def corner(slide):
    slide.shapes.add_picture(str(ASSET / 'corner.png'), Inches(11.111), Inches(0), Inches(2.222), Inches(2.222))


def header(slide, s, deck):
    tracker(slide, deck, s.get('section'))
    text(slide, MX, 0.889, 9.028, 0.21, [[(s['eyebrow'].upper(), 'sub', 14, RUST, 1.0)]], spacing=1.0, name='eyebrow')
    h = s['heading']
    size = fit(lambda p: [[(h, 'title', p)]], 9.028, 0.5, 30, 18, 1.0, what=h)
    text(slide, MX, 1.139, 9.028, 0.5, [[(h, 'title', size, INK)]], spacing=1.0, anchor=MSO_ANCHOR.MIDDLE, name='heading')
    if s.get('description'):
        d = s['description']
        size = fit(lambda p: [[(d, 'light', p)]], 8.82, 0.46, 15, 12, 1.22, what=d)
        vline(slide, MX + 0.021, 1.76, 0.48, RUST, 3, DOTS)
        text(slide, 1.097, 1.736, 8.82, 0.53, [[(d, 'light', size, INK)]], spacing=1.22, name='description')


def footer(slide, s, n, deck):
    if s.get('source'):
        src = s['source']
        size = fit(lambda p: [[(src, 'body', p)]], 9.4, 0.21, 12, 9, 1.0, what=src)
        text(slide, MX, 6.889, 9.4, 0.21, [[(src, 'body', size, MUTED)]], spacing=1.0, name='source')
    text(slide, 10.444, 6.875, 2.0, 0.24, [[(f'{n:02d} / {deck.total:02d}', 'doto', 14, RUST)]],
         align=PP_ALIGN.RIGHT, spacing=1.0, name='page')


def bib(slide, deck, px, py):
    deck.fig += 1
    label = f'FIG {deck.fig:02d}'
    w = width_in(label, 'doto', 12, 1) + 0.46
    x0, y0 = px + 0.139, py - 0.139
    rect(slide, x0, y0, w, 0.25, INK)
    dot(slide, x0 + 0.11, y0 + 0.125, 0.056, PAPER)
    dot(slide, x0 + w - 0.11, y0 + 0.125, 0.056, PAPER)
    text(slide, x0 + 0.17, y0, w - 0.34, 0.25, [[(label, 'doto', 12, PAPER, 1)]],
         align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)


def panel(slide, deck, x, y, w, h, image=None, native=None):
    rect(slide, x, y, w, h, None, LINE, 1)  # no fill: charts sit on the paper
    ix, iy, iw, ih = x + 0.167, y + 0.167, w - 0.334, h - 0.334
    native = native or (image if image in NATIVE else None)  # content may name a native chart in place of a png
    if native:
        NATIVE[native](slide, ix, iy + 0.1, iw, ih - 0.1)
    else:
        picture_fit(slide, PNG / image, ix, iy, iw, ih)
    bib(slide, deck, x, y)


def takeaways(slide, items, x, y, w, h, start, floor, num_pt, gap=0.15, numbers=None):
    """Numbered takeaways: Doto numeral, hairline above each, bold ink lead + muted support."""
    if not items:
        return
    numbers = numbers or range(1, len(items) + 1)
    nw = 0.389 if num_pt >= 18 else 0.333
    tx, tw = x + nw + 0.139, w - nw - 0.139
    pad = 0.09
    avail = h - len(items) * pad - gap * (len(items) - 1)
    size = fit(lambda p: [[(t['lead'] + ' ', 'sub', p + 2), (t['support'], 'body', p)] for t in items],
               tw, avail, start, floor, 1.3, what=items[0]['lead'])
    yy = y
    for t, no in zip(items, numbers):
        runs = [(t['lead'] + ' ', 'sub', size + 2, INK), (t['support'], 'body', size, MUTED)]
        ph = para_h([r[:3] for r in runs], tw, 1.3)
        hline(slide, x, yy, w, LINE, 1)
        text(slide, x, yy + pad, nw, 0.3, [[(f'{no:02d}', 'doto', num_pt, RUST)]], spacing=1.0)
        text(slide, tx, yy + pad, tw, ph + 0.02, [runs], spacing=1.3)
        yy += pad + ph + gap


# ---------- tables (standings style) ----------
def set_border(cell, side, color=None, pt=0.0, dash=None):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn(f'a:{side}')):
        tcPr.remove(old)
    ln = etree.Element(qn(f'a:{side}'), w=str(int(Pt(pt))) if color else '0', cap='rnd')
    if color:
        etree.SubElement(etree.SubElement(ln, qn('a:solidFill')), qn('a:srgbClr'), val=color.lstrip('#'))
        if dash:
            etree.SubElement(ln, qn('a:prstDash'), val=dash)
    else:
        etree.SubElement(ln, qn('a:noFill'))
    order = ['lnL', 'lnR', 'lnT', 'lnB']
    present = {o: tcPr.find(qn(f'a:{o}')) for o in order}
    present[side] = ln
    for el in present.values():
        if el is not None and el.getparent() is tcPr:
            tcPr.remove(el)
    for o in reversed(order):  # schema order: borders first, then fill
        if present[o] is not None:
            tcPr.insert(0, present[o])


def is_num(s):
    s = s.strip()
    return bool(s) and len(s) <= 22 and (s[0].isdigit() or (s[0] in '−-+€$£~(' and any(c.isdigit() for c in s[:4])))


def table(slide, tbl, x, y, w, max_h, body_pt=12, floor=9):
    head = [str(c) for c in tbl['header']]
    rows = [[str(c) for c in r] for r in tbl['rows']]
    ncol = len(head)
    rows = [(r + [''] * ncol)[:ncol] for r in rows]
    companies = [c if c in ('adidas', 'PUMA', 'On') else None for c in head]
    num = [c > 0 and all(is_num(r[c]) or r[c] in ('', '–', 'n/a', 'n.m.') for r in rows) for c in range(ncol)]
    pad_x, pad_y = 0.139, 0.083

    def cell_font(c, i, pt):
        if i == 0:
            return 'sub', pt + 3
        if c == 0:
            return 'cond', pt + 1.5
        return ('conds', pt + 2) if num[c] else ('body', pt)

    def layout(pt):
        grid = [head] + rows
        need = []
        for c in range(ncol):
            longest = max(width_in(wd, *cell_font(c, i, pt)) for i, r in enumerate(grid) for wd in (r[c].split() or ['']))
            full = max(width_in(r[c], *cell_font(c, i, pt)) for i, r in enumerate(grid))
            extra = 0.22 if companies[c] else 0
            need.append((longest + 2 * pad_x + extra, full + 2 * pad_x + extra))
        mins = [a for a, _ in need]
        wants = [max(a, min(b, w * 0.42)) for a, b in need]
        if sum(wants) <= w:
            widths = [wv + (w - sum(wants)) * wv / sum(wants) for wv in wants]
        else:
            flex = sum(wv - mv for wv, mv in zip(wants, mins)) or 1
            over = sum(wants) - w
            widths = [wv - over * (wv - mv) / flex for wv, mv in zip(wants, mins)]
        hs = []
        for i, r in enumerate(grid):
            nl = max(lines_for([(r[c], *cell_font(c, i, pt))], widths[c] - 2 * pad_x - (0.22 if companies[c] and i == 0 else 0))
                     for c in range(ncol))
            hs.append(nl * max(cell_font(c, i, pt)[1] for c in range(ncol)) * 1.18 / 72 + 2 * pad_y + 0.03)
        return widths, hs

    pt = body_pt
    widths, hs = layout(pt)
    while sum(hs) > max_h and pt > floor:
        pt -= 0.5
        widths, hs = layout(pt)
    if sum(hs) > max_h + 1e-6:
        raise SystemExit(f'table does not fit at {floor} pt: {head}')
    gf = slide.shapes.add_table(len(rows) + 1, ncol, Inches(x), Inches(y), Inches(w), Inches(sum(hs)))
    t = gf.table
    tblPr = t._tbl.tblPr
    for flag in ('firstRow', 'bandRow'):
        tblPr.set(flag, '0')
    sid = tblPr.find(qn('a:tableStyleId'))
    if sid is not None:
        sid.text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'
    for c, cw in enumerate(widths):
        t.columns[c].width = Inches(cw)
    for i, r in enumerate([head] + rows):
        t.rows[i].height = Inches(hs[i])
        for c, val in enumerate(r):
            cell = t.cell(i, c)
            cell.margin_left = cell.margin_right = Inches(pad_x)
            cell.margin_top = cell.margin_bottom = Inches(pad_y)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            fill = INK if i == 0 else (CHIP if i % 2 == 1 else None)
            if fill:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGB(fill)
            else:
                cell.fill.background()
            size_for_row = max(cell_font(cc, i, pt)[1] for cc in range(ncol))
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if num[c] else PP_ALIGN.LEFT
            p.line_spacing = Pt(size_for_row * 1.18)
            if i == 0 and companies[c]:
                d = p.add_run()
                d.text = '○ ' if val == 'adidas' else '● '  # ink dot would vanish on the ink header
                style(d, 'body', pt + 3, PAPER if val == 'adidas' else CO[val])
            role, size = cell_font(c, i, pt)
            run = p.add_run()
            run.text = val
            style(run, role, size, PAPER if i == 0 else INK)
            for side in ('lnL', 'lnR', 'lnT', 'lnB'):
                set_border(cell, side)
            if i == 0:
                set_border(cell, 'lnB', RUST, 3)
            elif i == len(rows):
                set_border(cell, 'lnB', INK, 2)
            if c == 0 and i > 0:
                set_border(cell, 'lnL', RUST, 3, 'sysDot')
    return gf


# ---------- key figures ----------
def figures_open(slide, figs, y, colw):
    for i, f in enumerate(figs):
        x = MX + i * colw
        pad = 0 if i == 0 else 0.278
        if i:
            vline(slide, x, y, 1.0, LINE, 1)
        w = colw - pad - 0.278
        v = f['value']
        size = fit(lambda p: [[(v, 'condx', p)]], w, 0.5, 32, 22, 1.1, what=v)
        text(slide, x + pad, y, w, 0.5, [[(v, 'condx', size, INK)]], spacing=1.0, anchor=MSO_ANCHOR.BOTTOM)
        hline(slide, x + pad, y + 0.6, w, CO[f.get('company')], 3, DOTS)
        lab = f['label'].upper()
        ls = fit(lambda p: [[(lab, 'semi', p)]], w, 0.34, 12, 9, 1.2, what=lab)
        text(slide, x + pad, y + 0.68, w, 0.34, [[(lab, 'semi', ls, MUTED, 0.75)]], spacing=1.2)


def figures_hero(slide, figs, xs, y, colw):
    for f, x in zip(figs, xs):
        v, lab = f['value'], f['label'].upper()
        vw = min(colw, width_in(v, 'condx', 22) + 0.24)
        rect(slide, x, y, vw, 0.45, PAPER)
        text(slide, x, y, vw, 0.42, [[(v, 'condx', 22, INK)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE,
             spacing=1.0)
        hline(slide, x + 0.06, y + 0.41, vw - 0.12, CO[f.get('company')], 3, DOTS)
        ls = fit(lambda p: [[(lab, 'semi', p)]], colw - 0.3, 0.2, 12, 9, 1.0, what=lab)
        lw = min(colw, width_in(lab, 'semi', ls, 0.75) + 0.26)
        rect(slide, x, y + 0.56, lw, 0.26, PAPER)
        text(slide, x, y + 0.56, lw, 0.26, [[(lab, 'semi', ls, INK, 0.75)]], align=PP_ALIGN.CENTER,
             anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)


def chip(slide, s, y, size=15):
    w = min(11.111, width_in(s, 'semi', size) + 0.3)
    x = SW / 2 - w / 2
    rect(slide, x, y, w, 0.4, PAPER)
    text(slide, x, y, w, 0.4, [[(s, 'semi', size, INK)]], align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)


# ---------- native charts (legible versions of three chart-book figures) ----------
def _no_fill(cs):
    """Transparent chart: no fill or border on the chart area and the plot area."""
    for parent in (cs, cs.find(qn('c:chart')).find(qn('c:plotArea'))):
        for old in parent.findall(qn('c:spPr')):
            parent.remove(old)
        sp = etree.SubElement(parent, qn('c:spPr'))
        etree.SubElement(sp, qn('a:noFill'))
        etree.SubElement(etree.SubElement(sp, qn('a:ln')), qn('a:noFill'))
        if parent is cs:  # c:spPr must come before c:txPr / c:externalData etc. in chartSpace
            anchor = cs.find(qn('c:txPr'))
            if anchor is not None:
                cs.remove(sp)
                anchor.addprevious(sp)


def _chart(slide, kind, x, y, w, h, cd, legend=True):
    ch = slide.shapes.add_chart(kind, Inches(x), Inches(y), Inches(w), Inches(h), cd).chart
    _no_fill(ch._chartSpace)
    ch.font.name, ch.font.size = 'Barlow', Pt(11)
    ch.font.color.rgb = RGB(MUTED)
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
        ch.legend.font.size = Pt(11)
    va, ca = ch.value_axis, ch.category_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGB(LINE)
    va.major_gridlines.format.line.width = Pt(0.75)
    va.format.line.fill.background()
    va.tick_labels.font.size = Pt(10)
    ca.format.line.color.rgb = RGB(INK)
    ca.tick_labels.font.size = Pt(11)
    ca.tick_label_position = XL_TICK_LABEL_POSITION.LOW
    return ch


def _columns(slide, x, y, w, h, cats, series, fmt_axis, fmt_label):
    cd = CategoryChartData()
    cd.categories = cats
    for co, vals in series:
        cd.add_series(co, vals)
    ch = _chart(slide, XL_CHART_TYPE.COLUMN_CLUSTERED, x, y, w, h, cd)
    ch.value_axis.tick_labels.number_format = fmt_axis
    ch.value_axis.tick_labels.number_format_is_linked = False
    plot = ch.plots[0]
    plot.gap_width, plot.overlap = 55, -8
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format, dl.number_format_is_linked = fmt_label, False
    dl.position = XL_LABEL_POSITION.OUTSIDE_END
    dl.font.size, dl.font.bold = Pt(10), True
    dl.font.color.rgb = RGB(INK)
    for s, (co, _) in zip(plot.series, series):
        s.format.fill.solid()
        s.format.fill.fore_color.rgb = RGB(CO[co])
        s.invert_if_negative = False
    return ch


def native_roic(slide, x, y, w, h):
    """ROIC minus WACC, percentage points, FY22-FY25 (chart_data roic, wacc)."""
    series = [(co, [round(r - DATA['wacc'][co], 1) for r in DATA['roic'][co]]) for co in ('adidas', 'PUMA', 'On')]
    _columns(slide, x, y, w, h, DATA['years'][1:], series, '+0"pp";−0"pp";0', '+0.0;−0.0;0.0')


def native_ccc(slide, x, y, w, h):
    """Cash conversion cycle in days, FY21-FY25 (chart_data ccc)."""
    series = [(co, [round(v) for v in DATA['ccc'][co]]) for co in ('adidas', 'PUMA', 'On')]
    _columns(slide, x, y, w, h, DATA['years'], series, '0', '0')


def native_football(slide, x, y, w, h):
    """Each method's range as % of the current share price, all three companies on one axis; 100% = price."""
    short = [('DCF Gordon', 'DCF Gordon'), ('DCF exit', 'DCF exit multiple'), ('Scenarios', 'Scenarios'),
             ('Relative', 'Peer multiples'), ('2-year', '2-year trading range')]
    cats, base, span, cols, labels = [], [], [], [], []
    for co in ('adidas', 'PUMA', 'On'):
        p, cur = DATA['price'][co], '$' if co == 'On' else '€'
        for m in DATA['football'][co]:
            if not all(isinstance(m[k], (int, float)) for k in ('lo', 'hi')):
                continue  # "n.m." ranges are not plotted
            name = next(v for k, v in short if m['method'].startswith(k))
            point = abs(m['hi'] - m['lo']) < 1e-9
            rng = f'{cur}{m["lo"]:.2f} point' if point else f'{cur}{m["lo"]:.0f}–{m["hi"]:.0f}'
            cats.append(f'{co} · {name}  {rng}')
            lo, hi = m['lo'] / p * 100, m['hi'] / p * 100
            base.append(round(lo, 1))
            span.append(round(max(hi - lo, 1.5), 1))
            cols.append(CO[co])
            labels.append(rng)
    cd = CategoryChartData()
    cd.categories = cats
    cd.add_series('base', base)
    cd.add_series('range', span)
    ch = _chart(slide, XL_CHART_TYPE.BAR_STACKED, x, y, w, h, cd, legend=False)
    va, ca = ch.value_axis, ch.category_axis
    top = 25 * -(-max(b_ + s_ for b_, s_ in zip(base, span)) // 25)  # axis end: next 25% above the longest bar
    va.minimum_scale, va.maximum_scale, va.major_unit = 0, top, 25 if top <= 225 else 50
    va.tick_labels.number_format, va.tick_labels.number_format_is_linked = '0"%"', False
    ca.reverse_order = True
    ca.tick_labels.font.size = Pt(10)
    ca.format.line.fill.background()
    va.tick_label_position = XL_TICK_LABEL_POSITION.HIGH  # categories reversed: keep % labels at the bottom
    plot = ch.plots[0]
    plot.gap_width = 40
    b, r = plot.series
    b.format.fill.background()
    b.format.line.fill.background()
    for pt_, c, lab in zip(r.points, cols, labels):
        pt_.format.fill.solid()
        pt_.format.fill.fore_color.rgb = RGB(c)
    # fix the inner plot area so the price line (100%) can be drawn exactly over it
    lx, ly, lw, lh = 0.40, 0.03, 0.58, 0.88
    pa = ch._chartSpace.find('.//' + qn('c:plotArea'))
    lay = pa.find(qn('c:layout'))
    if lay is None:
        lay = etree.Element(qn('c:layout'))
        pa.insert(0, lay)
    for old in lay.findall(qn('c:manualLayout')):
        lay.remove(old)
    ml = etree.SubElement(lay, qn('c:manualLayout'))
    for tag, val in (('layoutTarget', 'inner'), ('xMode', 'edge'), ('yMode', 'edge'),
                     ('x', lx), ('y', ly), ('w', lw), ('h', lh)):
        etree.SubElement(ml, qn(f'c:{tag}'), val=str(val))
    px = x + w * (lx + lw * 100 / top)
    vline(slide, px, y + h * ly, h * lh, RUST, 1.5, MSO_LINE_DASH_STYLE.DASH)
    text(slide, px - 0.7, y - 0.1, 1.4, 0.16, [[('SHARE PRICE = 100%', 'bold', 9, RUST, 0.5)]],
         align=PP_ALIGN.CENTER, spacing=1.0)


def native_leverage(slide, x, y, w, h):
    """Net debt incl. leases / adj. EBITDA (x), FY21-FY25 (chart_data leverage; On FY21 not available)."""
    series = [(co, [None if v is None else round(v, 1) for v in DATA['leverage'][co]]) for co in ('adidas', 'PUMA', 'On')]
    ch = _columns(slide, x, y, w, h, DATA['years'], series, '0.0"x";−0.0"x";0', '0.0;−0.0;0.0')
    ch.plots[0].data_labels.font.size = Pt(9)


def native_fcf(slide, x, y, w, h):
    """Free cash flow after leases, EUR m (On converted at the year's rate), FY21-FY25 (chart_data fcf_eur)."""
    series = [(co, [round(v) for v in DATA['fcf_eur'][co]]) for co in ('adidas', 'PUMA', 'On')]
    ch = _columns(slide, x, y, w, h, DATA['years'], series, '#,##0;−#,##0;0', '#,##0;−#,##0;0')
    ch.plots[0].data_labels.font.size = Pt(9)
    ch.value_axis.major_unit = 1000


def native_roe(slide, x, y, w, h):
    """Return on equity, %, FY22-FY25 (chart_data roe)."""
    cd = CategoryChartData()
    cd.categories = DATA['years'][1:]
    cos = ('adidas', 'PUMA', 'On')
    for co in cos:
        cd.add_series(co, [round(v, 1) for v in DATA['roe'][co]])
    ch = _chart(slide, XL_CHART_TYPE.LINE_MARKERS, x, y, w, h, cd)
    va = ch.value_axis
    va.tick_labels.number_format, va.tick_labels.number_format_is_linked = '0"%";−0"%";0"%"', False
    plot = ch.plots[0]
    plot.has_data_labels = True
    dl = plot.data_labels
    dl.number_format, dl.number_format_is_linked = '0.0;−0.0;0.0', False
    dl.position = XL_LABEL_POSITION.ABOVE
    dl.font.size, dl.font.bold = Pt(10), True
    for s, co in zip(plot.series, cos):
        s.smooth = False
        s.format.line.color.rgb = RGB(CO[co])
        s.format.line.width = Pt(2.5)
        s.marker.style = 8  # circle
        s.marker.size = 7
        s.marker.format.fill.solid()
        s.marker.format.fill.fore_color.rgb = RGB(CO[co])
        s.marker.format.line.color.rgb = RGB(CO[co])
        s.data_labels.show_value = True
        s.data_labels.font.color.rgb = RGB(CO[co])
        s.data_labels.font.size, s.data_labels.font.bold = Pt(10), True
        s.data_labels.number_format, s.data_labels.number_format_is_linked = '0.0;−0.0;0.0', False
        for i, pt_ in enumerate(s.points):  # place each label away from the other lines
            dl_ = pt_.data_label
            dl_.position = POS_ROE[co][i]
            dl_.font.size, dl_.font.bold = Pt(10), True
            dl_.font.color.rgb = RGB(CO[co])


A, B, R = XL_LABEL_POSITION.ABOVE, XL_LABEL_POSITION.BELOW, XL_LABEL_POSITION.RIGHT
POS_ROE = {'adidas': [A, B, R, A], 'PUMA': [A, A, B, B], 'On': [B, A, A, A]}  # ponytail: fixed to FY22-25 data; revisit if ROE moves


def native_space(slide, x, y, w, h):
    """SPACE matrix drawn with shapes: -4..4 on both axes, quadrant names, one dot per company (chart_data space)."""
    side = min(h - 0.55, w - 0.9)
    px, py = x + 0.75 + (w - 0.9 - side) / 2, y + 0.05
    u = side / 8
    X = lambda v: px + (v + 4) * u
    Y = lambda v: py + (4 - v) * u
    for k in range(-4, 5):
        if k:
            hline(slide, px, Y(k), side, LINE, 1, DOTS)
            vline(slide, X(k), py, side, LINE, 1, DOTS)
        text(slide, X(k) - 0.2, py + side + 0.04, 0.4, 0.18, [[(f'{k}'.replace('-', '−'), 'body', 10, MUTED)]],
             align=PP_ALIGN.CENTER, spacing=1.0)
        text(slide, px - 0.36, Y(k) - 0.09, 0.3, 0.18, [[(f'{k}'.replace('-', '−'), 'body', 10, MUTED)]],
             align=PP_ALIGN.RIGHT, spacing=1.0)
    hline(slide, px, Y(0), side, INK, 1.25)
    vline(slide, X(0), py, side, INK, 1.25)
    for qx, qy, q in ((2, 3.4, 'AGGRESSIVE'), (-2, 3.4, 'CONSERVATIVE'), (-2, -3.4, 'DEFENSIVE'), (2, -3.4, 'COMPETITIVE')):
        text(slide, X(qx) - 1.0, Y(qy) - 0.1, 2.0, 0.2, [[(q, 'bold', 11, MUTED, 1.5)]], align=PP_ALIGN.CENTER, spacing=1.0)
    text(slide, px, py + side + 0.27, side, 0.2, [[('Industry strength + competitive advantage', 'body', 10, MUTED)]],
         align=PP_ALIGN.CENTER, spacing=1.0)
    lab = slide.shapes.add_textbox(Inches(px - 0.75 - side / 2 + 0.1), Inches(py + side / 2 - 0.1), Inches(side), Inches(0.2))
    lab.rotation = 270
    tf = lab.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = 'Financial strength + environmental stability'
    style(r, 'body', 10, MUTED)
    points = {}
    for co, (sx, sy) in DATA['space'].items():
        points.setdefault((sx, sy), []).append(co)
    d = 0.24
    for (sx, sy), cos in points.items():
        n = len(cos)
        for i, co in enumerate(cos):
            dot(slide, X(sx) + (i - (n - 1) / 2) * d * 0.8, Y(sy), d, CO[co])
        label = f'{" · ".join(cos)}  ({sx}, {sy})'.replace('-', '−')
        text(slide, X(sx) + (n - 1) * d * 0.4 + d / 2 + 0.08, Y(sy) - 0.11, 2.4, 0.22, [[(label, 'bold', 12, INK)]],
             spacing=1.0)


def native_sensitivity(slide, x, y, w, h):
    """Gordon value per share, WACC (rows) x terminal growth (columns), one grid per company (chart_data sensitivity).
    Shaded cells are at or above the share price; the base case is outlined in rust."""
    gap = 0.3
    gw = (w - 2 * gap) / 3
    lab_w = 0.62
    cw = (gw - lab_w) / 5
    rh = (h - 0.62) / 6
    for k, co in enumerate(('adidas', 'PUMA', 'On')):
        s, price, cur = DATA['sensitivity'][co], DATA['price'][co], '$' if co == 'On' else '€'
        gx = x + k * (gw + gap)
        dot(slide, gx + 0.08, y + 0.11, 0.15, CO[co])
        text(slide, gx + 0.22, y, gw - 0.22, 0.24, [[(co, 'cond', 14, INK), (f'   price {cur}{price:.2f}', 'body', 11, MUTED)]],
             spacing=1.0, anchor=MSO_ANCHOR.MIDDLE)
        top = y + 0.32
        text(slide, gx, top, lab_w, rh, [[('WACC \\ g', 'bold', 10, RUST)]], anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)
        for j, g in enumerate(s['g']):
            text(slide, gx + lab_w + j * cw, top, cw, rh, [[(f'{g:.1f}%', 'bold', 11, MUTED)]],
                 align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)
        hline(slide, gx, top + rh, gw, INK, 1)
        for i, wc in enumerate(s['wacc']):
            ry = top + (i + 1) * rh
            text(slide, gx, ry, lab_w, rh, [[(f'{wc:.2f}%', 'bold', 11, MUTED)]], anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)
            for j, v in enumerate(s['value'][i]):
                cx = gx + lab_w + j * cw
                above = v >= price
                base = i == 2 and j == 2
                if above or base:
                    rect(slide, cx + 0.02, ry + 0.02, cw - 0.04, rh - 0.04, CHIP if above else None,
                         RUST if base else None, 2 if base else 1)
                text(slide, cx, ry, cw, rh, [[(f'{v:.1f}', 'conds' if not above else 'cond', 13, INK if above or base else MUTED)]],
                     align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, spacing=1.0)
    ly = y + h - 0.2
    rect(slide, x, ly + 0.03, 0.26, 0.15, CHIP)
    rect(slide, x + 3.15, ly + 0.03, 0.26, 0.15, None, RUST, 2)
    text(slide, x + 0.34, ly, 2.8, 0.2, [[('at or above the share price', 'body', 10, MUTED)]], spacing=1.0)
    text(slide, x + 3.49, ly, 3.5, 0.2, [[('base case (Gordon growth, value per share)', 'body', 10, MUTED)]], spacing=1.0)


NATIVE = {'roic_spread': native_roic, 'ccc': native_ccc, 'football': native_football, 'leverage': native_leverage,
          'fcf': native_fcf, 'roe': native_roe, 'space': native_space, 'sensitivity': native_sensitivity}


# ---------- layouts ----------
def L_cover(slide, s, deck, n):
    slide.shapes.add_picture(str(ASSET / 'cover_bg.png'), 0, 0, Inches(SW), Inches(SH))
    slide.shapes.add_picture(str(ASSET / 'cover_title.png'), Inches(1.111), Inches(1.639), Inches(11.111), Inches(2.222))
    chip(slide, deck.meta['subtitle'], 4.083)
    figures_hero(slide, s['figures'][:4], [MX + i * 2.931 for i in range(4)], 5.361, 2.764)
    text(slide, MX, 6.889, CW, 0.21, [[(deck.meta['date'], 'body', 12, INK)]], align=PP_ALIGN.RIGHT, spacing=1.0)


def L_closing(slide, s, deck, n):
    slide.shapes.add_picture(str(ASSET / 'closing_bg.png'), 0, 0, Inches(SW), Inches(SH))
    slide.shapes.add_picture(str(ASSET / 'qa_title.png'), Inches(1.111), Inches(1.181), Inches(11.111), Inches(2.014))
    chip(slide, s['chip'], 3.472)
    figures_hero(slide, s['figures'][:2], [3.0 + i * 3.778 for i in range(2)], 5.361, 3.556)
    text(slide, MX, 6.889, CW, 0.21, [[(deck.meta['team'], 'body', 12, INK)]], align=PP_ALIGN.RIGHT, spacing=1.0)


def frame(slide, s, deck, n):
    bg(slide)
    corner(slide)
    header(slide, s, deck)
    footer(slide, s, n, deck)
    lane(slide, n, deck.total, flag=s['layout'] == 'conclusion')


def L_agenda(slide, s, deck, n):
    frame(slide, s, deck, n)
    colw, rowh = 5.528, 1.222
    tw = colw - 1.055
    for i, sec in enumerate(deck.sections[:6]):
        x, y = MX + (i // 3) * (colw + 0.5), BAND_Y + (i % 3) * rowh
        hline(slide, x, y, colw, LINE, 1.5)
        text(slide, x, y + 0.167, 0.833, 0.5, [[(f'{i + 1:02d}', 'doto', 32, RUST)]], spacing=1.0)
        text(slide, x + 1.055, y + 0.167, tw, 0.35, [[(sec['name'], 'sub', 21, INK)]], spacing=1.1)
        d = sec['agenda']
        size = fit(lambda p: [[(d, 'body', p)]], tw, 0.55, 13, 11, 1.3, what=d)
        text(slide, x + 1.055, y + 0.53, tw, 0.6, [[(d, 'body', size, MUTED)]], spacing=1.3)


def L_summary(slide, s, deck, n):
    frame(slide, s, deck, n)
    w, rowh = 7.333, BAND_H / 3
    tw = w - 0.861
    for i, m in enumerate(s['messages'][:3]):
        y = BAND_Y + i * rowh
        hline(slide, MX, y, w, LINE, 1)
        text(slide, MX, y + 0.139, 0.667, 0.5, [[(f'{i + 1:02d}', 'doto', 32, RUST)]], spacing=1.0)
        lead, sup = m['lead'], m['support']
        ls = fit(lambda p: [[(lead, 'sub', p)]], tw, 0.34, 20, 15, 1.1, what=lead)
        text(slide, MX + 0.861, y + 0.139, tw, 0.34, [[(lead, 'sub', ls, INK)]], spacing=1.1)
        ss = fit(lambda p: [[(sup, 'body', p)]], tw, rowh - 0.62, 13, 11, 1.3, what=sup)
        text(slide, MX + 0.861, y + 0.52, tw, rowh - 0.6, [[(sup, 'body', ss, MUTED)]], spacing=1.3)
    vx = 8.667
    vline(slide, vx, BAND_Y, BAND_H, LINE, 1)
    x, vw = vx + 0.278, 3.778 - 0.278
    text(slide, x, BAND_Y, vw, 0.21, [[('VALUE VS PRICE, BY LANE', 'bold', 12, RUST, 1.5)]], spacing=1.0)
    lh = (BAND_H - 0.4) / 3
    for i, ln in enumerate(s['lanes'][:3]):
        y = BAND_Y + 0.42 + i * lh
        text(slide, x, y, 0.35, 0.45, [[(str(i + 1), 'doto', 28, LINE)]], spacing=1.0)
        dot(slide, x + 0.52, y + 0.18, 0.125, CO[ln['company']])
        text(slide, x + 0.66, y + 0.02, vw - 0.66, 0.34, [[(ln['company'], 'sub', 19, INK)]], spacing=1.1)
        v = ln['verdict']
        vs = fit(lambda p: [[(v, 'lightit', p)]], vw - 0.45, lh - 0.6, 13, 11, 1.3, what=v)
        text(slide, x + 0.45, y + 0.42, vw - 0.45, lh - 0.55, [[(v, 'lightit', vs, MUTED)]], spacing=1.3)
        hline(slide, x, y + lh - 0.1, vw, LINE, 2, DOTS)


GRAPHICS = ['dots_shoe.png', 'dots_ball.png', 'dots_jersey.png', 'dots_stopwatch.png']


def L_section(slide, s, deck, n):
    bg(slide)
    k, total = s['section'], len(deck.sections)
    sec = deck.sections[k - 1]
    slide.shapes.add_picture(str(ASSET / 'section_track.png'), Inches(6.667), 0, Inches(SW - 6.667), Inches(SH))
    text(slide, MX, 0.889, 6, 0.21, [[(f'LAP {k:02d} / {total:02d}', 'bold', 12, RUST, 1.5)]], spacing=1.0)
    text(slide, MX, 1.3, 5, 2.0, [[(f'{k:02d}', 'doto', 150, RUST)]], spacing=0.9)
    name, one = sec['name'], sec['oneliner']
    ts = fit(lambda p: [[(name, 'title', p)]], 6.944, 0.8, 44, 24, 1.0, what=name)
    text(slide, MX, 3.35, 6.944, 0.8, [[(name, 'title', ts, INK)]], spacing=1.0, anchor=MSO_ANCHOR.MIDDLE)
    os_ = fit(lambda p: [[(one, 'lightit', p)]], 6.25, 0.5, 16, 12, 1.3, what=one)
    text(slide, MX, 4.236, 6.25, 0.5, [[(one, 'lightit', os_, MUTED)]], spacing=1.3)
    g = ASSET / GRAPHICS[(k - 1) % 4]
    iw, ih = Image.open(g).size
    gh = 1.2
    slide.shapes.add_picture(str(g), Inches(0.736), Inches(4.75), Inches(gh * iw / ih), Inches(gh))
    for i in range(total):
        x = MX + i * (0.694 + 0.194)
        state = 'done' if i + 1 < k else 'now' if i + 1 == k else 'ahead'
        hline(slide, x, 6.111, 0.694, {'done': INK, 'now': RUST, 'ahead': LINE}[state], 3,
              DOTS if state == 'ahead' else None)
        text(slide, x, 6.19, 0.694, 0.22, [[(f'{i + 1:02d}', 'bold' if state == 'now' else 'body', 12,
                                               INK if state == 'now' else MUTED)]], spacing=1.0)
    lane(slide, n, deck.total)


def L_chart(slide, s, deck, n):
    frame(slide, s, deck, n)
    panel(slide, deck, MX, BAND_Y, 6.667, BAND_H, s.get('image'), s.get('native'))
    takeaways(slide, s['takeaways'][:4], 7.889, BAND_Y, 4.556, BAND_H, 13, 11, 18)


def L_pair(slide, s, deck, n):
    frame(slide, s, deck, n)
    for i, (img, tks) in enumerate(zip(s['images'], s['takeaways'])):
        x = MX + i * (5.611 + 0.333)
        panel(slide, deck, x, BAND_Y, 5.611, 2.639, img)
        takeaways(slide, tks[:2], x, 5.167, 5.611, 1.389, 12, 10, 15, gap=0.08)


def L_wide(slide, s, deck, n):
    frame(slide, s, deck, n)
    panel(slide, deck, MX, BAND_Y, CW, 2.5, s['image'])
    tks = s['takeaways'][:4]
    for c in range(2):  # row-first numbering: 01 02 / 03 04
        col = tks[c::2]
        takeaways(slide, col, MX + c * (5.5 + 0.556), 5.111, 5.5, 1.444, 12, 10, 15, gap=0.08,
                  numbers=[c + 1 + 2 * r for r in range(len(col))])


def L_table(slide, s, deck, n):
    frame(slide, s, deck, n)
    table(slide, s['table'], MX, BAND_Y, CW, BAND_H, 12, 9)


def L_combo(slide, s, deck, n):
    frame(slide, s, deck, n)
    table(slide, s['table'], MX, BAND_Y, 5.556, 2.4, 12, 9)
    takeaways(slide, s['takeaways'][:2], MX, 5.194, 5.556, 1.36, 12, 10, 15, gap=0.08)
    panel(slide, deck, 6.778, BAND_Y, 5.667, 2.917, s['image'])
    st = s['stat']
    hline(slide, 6.778, 5.556, 5.667, RUST, 3, DOTS)
    vw = width_in(st['value'], 'condx', 40) + 0.1
    text(slide, 6.778, 5.66, vw, 0.66, [[(st['value'], 'condx', 40, INK)]], spacing=1.0)
    lab = st['label'].upper()
    lw = 11.55 - (6.778 + vw + 0.2)
    ls = fit(lambda p: [[(lab, 'bold', p)]], lw, 0.6, 12, 9, 1.25, what=lab)
    text(slide, 6.778 + vw + 0.2, 5.74, lw, 0.6, [[(lab, 'bold', ls, MUTED, 0.75)]], spacing=1.25)
    picture_fit(slide, ASSET / 'dots_stopwatch.png', 11.681, 5.736, 0.764, 0.840)


def L_conclusion(slide, s, deck, n):
    frame(slide, s, deck, n)
    figures_open(slide, s['figures'][:3], BAND_Y, CW / 3)
    lede = s['lede']
    size = fit(lambda p: [[(lede, 'body', p)]], CW, 0.6, 14, 12, 1.3, what=lede)
    text(slide, MX, 3.861, CW, 0.6, [[(lede, 'body', size, MUTED)]], spacing=1.3)
    table(slide, s['table'], MX, 4.583, CW, 1.972, 13, 10)


LAYOUTS = {'cover': L_cover, 'closing': L_closing, 'agenda': L_agenda, 'summary': L_summary, 'section': L_section,
           'chart': L_chart, 'pair': L_pair, 'wide': L_wide, 'table': L_table, 'combo': L_combo,
           'conclusion': L_conclusion}


def build(path):
    deck = Deck(json.loads(Path(path).read_text(encoding='utf-8')))
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)
    blank = prs.slide_layouts[6]
    for n, s in enumerate(deck.slides, 1):
        slide = prs.slides.add_slide(blank)
        LAYOUTS[s['layout']](slide, s, deck, n)
        if s.get('notes'):
            slide.notes_slide.notes_text_frame.text = s['notes']
    prs.save(OUT)
    return deck


def check(path=OUT):
    prs = Presentation(path)
    W, H, bad = prs.slide_width, prs.slide_height, []
    for n, slide in enumerate(prs.slides, 1):
        for sh in slide.shapes:
            if sh.left < -1 or sh.top < -1 or sh.left + sh.width > W + 1 or sh.top + sh.height > H + 1:
                bad.append(f'slide {n}: {sh.name} outside the slide')
            if sh.shape_type == 13:
                iw, ih = sh.image.size
                if abs(sh.width / sh.height - iw / ih) > 0.01 * iw / ih:
                    bad.append(f'slide {n}: {sh.name} aspect distorted')
            if sh.has_table and sh.top + sh.height > Inches(BAND_Y + BAND_H) + 1:
                bad.append(f'slide {n}: table runs below the content band')
    return len(prs.slides), bad


if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else HERE / 'content.json'
    deck = build(src)
    n, bad = check()
    print(f'{OUT.name}: {n} slides, {deck.fig} figures')
    print('\n'.join(bad) if bad else 'layout check: all shapes inside the slide, pictures undistorted')
    sys.exit(1 if bad else 0)
