#!/usr/bin/env python3
"""PowerPoint deck built straight from deliverables/slides/content.json ("chart book" look).

Run: .venv/bin/python deliverables/slides/build_pptx.py [content.json]
     -> deliverables/slides/Valuing_the_Race.pptx
Layouts: cover, agenda, chart, table, bullets, closing (see the content.json schema).
Charts are the PNGs in deliverables/charts/png/. After saving, the file is reopened and every shape
is checked to lie inside the slide and every picture to keep its aspect ratio; the build fails otherwise.
"""
import json
import math
import re
import sys
from pathlib import Path

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
PNG = ROOT / 'deliverables/charts/png'
OUT = HERE / 'Valuing_the_Race.pptx'

INK, MUTED, LINE, PANEL, WHITE = '#16120F', '#5E554E', '#E6E1DC', '#F4F1EE', '#FFFFFF'
ACCENT, RUST, SOFT = '#EE4B1F', '#B8390F', '#BDB4AB'
FONT = 'Inter Tight'
SW, SH = 13.333, 7.5
MX = 0.6                       # side margin
CW = SW - 2 * MX               # content width
TOP, BOTTOM = 1.95, 6.45       # content band below the title, above the source line
RGB = lambda h: RGBColor.from_string(h.lstrip('#').upper())


# ---------- text fitting (estimate: average glyph ~0.5 em, bold ~0.55 em) ----------
def n_lines(text, size, width_in, bold=False):
    cpl = max(1, int(width_in * 72 / (size * (0.55 if bold else 0.5)) * 0.92))  # 0.92 = word-wrap slack
    return sum(max(1, math.ceil(len(seg) / cpl)) for seg in str(text).split('\n'))


def fit(texts, width_in, height_in, start, floor, spacing=1.2, gap_pt=0, bold=False):
    """Largest point size in [floor, start] at which the paragraphs fit the box."""
    for size in range(start, floor - 1, -1):
        h = sum(n_lines(t, size, width_in, bold) for t in texts) * size * spacing / 72
        if h + gap_pt * max(0, len(texts) - 1) / 72 <= height_in:
            return size
    print(f'  warn: text may overflow at {floor}pt: {texts[0][:50]!r}...')
    return floor


# ---------- primitives ----------
def style_run(run, size, color=INK, bold=False, spc=None):
    f = run.font
    f.name, f.size, f.bold, f.color.rgb = FONT, Pt(size), bold, RGB(color)
    if spc:
        run._r.get_or_add_rPr().set('spc', str(spc))


def textbox(slide, x, y, w, h, paras, size, color=INK, bold=False, align=PP_ALIGN.LEFT,
            anchor=MSO_ANCHOR.TOP, spacing=1.2, gap_pt=0, bullet=None, spc=None):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    for i, text in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment, p.line_spacing = align, spacing
        if i:
            p.space_before = Pt(gap_pt)
        if bullet:
            pPr = p._p.get_or_add_pPr()
            pPr.set('marL', str(Pt(size * 1.1)))
            pPr.set('indent', str(-Pt(size * 1.1)))
            etree.SubElement(etree.SubElement(pPr, qn('a:buClr')), qn('a:srgbClr'), val=bullet.lstrip('#'))
            etree.SubElement(pPr, qn('a:buChar'), char='■')
        r = p.add_run()
        r.text = str(text)
        style_run(r, size, color, bold, spc)
    return tb


def rect(slide, x, y, w, h, fill):
    s = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = RGB(fill)
    s.line.fill.background()
    s.shadow.inherit = False
    return s


def rule(slide, x, y, w, color=LINE, weight=0.75):
    return rect(slide, x, y, w, weight / 72, color)


def bg(slide, color):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = RGB(color)


# ---------- shared slide furniture ----------
def header(slide, s):
    if s.get('eyebrow'):
        textbox(slide, MX, 0.45, CW, 0.25, [s['eyebrow'].upper()], 11, RUST, True, spc=140)
    title = s.get('title', '')
    textbox(slide, MX, 0.78, CW, 1.0, [title], fit([title], CW, 1.0, 26, 18, 1.1, bold=True),
            INK, True, spacing=1.1)
    rule(slide, MX, 1.8, CW, INK, 1)


def chrome(slide, s, n, total, footer):
    if s.get('source'):
        textbox(slide, MX, 6.58, CW, 0.28, [s['source']], 9, MUTED, anchor=MSO_ANCHOR.BOTTOM)
    rule(slide, MX, 6.95, CW)
    textbox(slide, MX, 7.03, CW - 1.2, 0.25, [footer], 9, MUTED)
    textbox(slide, SW - MX - 1.0, 7.03, 1.0, 0.25, [f'{n} / {total}'], 9, MUTED, align=PP_ALIGN.RIGHT)


def bullets(slide, items, x, y, w, h, start=18, floor=11):
    if not items:
        return
    gap = 10
    size = fit(items, w - 0.2, h, start, floor, 1.2, gap)
    textbox(slide, x, y, w, h, items, size, INK, spacing=1.2, gap_pt=gap, bullet=ACCENT)


def kpi_row(slide, kpis, y, dark=False):
    kpis = (kpis or [])[:4]
    if not kpis:
        return y
    gap, h = 0.25, 1.15
    w = (CW - gap * (len(kpis) - 1)) / len(kpis)
    for i, k in enumerate(kpis):
        x = MX + i * (w + gap)
        if not dark:
            rect(slide, x, y, w, h, PANEL)
        rule(slide, x, y, w, ACCENT, 3)
        val = str(k['value'])
        textbox(slide, x + 0.15, y + 0.15, w - 0.3, 0.55, [val],
                fit([val], w - 0.3, 0.55, 28, 14, 1.0, bold=True), WHITE if dark else INK, True, spacing=1.0)
        lab = str(k['label'])
        textbox(slide, x + 0.15, y + 0.72, w - 0.3, 0.38, [lab], fit([lab], w - 0.3, 0.38, 11, 8, 1.1),
                SOFT if dark else MUTED, spacing=1.1)
    return y + h + 0.3


def set_border(cell, side, color=None, weight=0.75):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn(f'a:{side}')):
        tcPr.remove(old)
    ln = etree.SubElement(tcPr, qn(f'a:{side}'), w=str(int(Pt(weight))) if color else '0')
    if color:
        etree.SubElement(etree.SubElement(ln, qn('a:solidFill')), qn('a:srgbClr'), val=color.lstrip('#'))
    else:
        etree.SubElement(ln, qn('a:noFill'))
    # schema order inside tcPr: lnL, lnR, lnT, lnB ... then fill; keep borders before any fill element
    fill = tcPr.find(qn('a:solidFill'))
    if fill is not None:
        tcPr.remove(fill)
        tcPr.append(fill)


NUMERIC = re.compile(r'^[\s\-–−+€$£(~≈<>]*\d')


def table(slide, tbl, x, y, w, h):
    header_row, rows = [str(c) for c in tbl['header']], [[str(c) for c in r] for r in tbl['rows']]
    ncol = len(header_row)
    rows = [(r + [''] * ncol)[:ncol] for r in rows]
    grid = [header_row] + rows
    weights = [min(40, max(6, max(len(r[c]) for r in grid))) for c in range(ncol)]
    widths = [w * wt / sum(weights) for wt in weights]
    # a column must hold its longest word on one line at 13pt bold (~0.6 em per glyph)
    need = [max(len(wd) for r in grid for wd in (r[c].split() or [''])) * 13 * 0.7 / 72 + 0.3 for c in range(ncol)]
    short = [c for c in range(ncol) if widths[c] < need[c]]
    if short:
        extra = sum(need[c] - widths[c] for c in short)
        rest = [c for c in range(ncol) if c not in short]
        pool = sum(widths[c] for c in rest)
        for c in short:
            widths[c] = need[c]
        for c in rest:
            widths[c] -= extra * widths[c] / pool
    pad_x, pad_y = 0.08, 0.03

    def heights(size):
        return [max(n_lines(r[c], size, widths[c] - 2 * pad_x, i == 0) for c in range(ncol)) * size * 1.2 / 72
                + 2 * pad_y + 0.02 for i, r in enumerate(grid)]

    size = next((s for s in range(13, 7, -1) if sum(heights(s)) <= h), 8)
    if sum(heights(size)) > h:
        print(f'  warn: table with {len(rows)} rows may overflow at 8pt')
    hs = heights(size)
    right = [c > 0 and all(NUMERIC.match(r[c]) or r[c] in ('', '–', '-', 'n/a', 'n.m.') for r in rows)
             for c in range(ncol)]
    gf = slide.shapes.add_table(len(grid), ncol, Inches(x), Inches(y), Inches(w), Inches(sum(hs)))
    t = gf.table
    tblPr = t._tbl.tblPr
    for flag in ('firstRow', 'bandRow'):
        tblPr.set(flag, '0')
    style = tblPr.find(qn('a:tableStyleId'))
    if style is not None:
        style.text = '{2D5ABB26-0587-4C30-8999-92F81FD0307C}'  # "No Style, No Grid"
    for c, cw in enumerate(widths):
        t.columns[c].width = Inches(cw)
    for i, r in enumerate(grid):
        t.rows[i].height = Inches(hs[i])
        for c, text in enumerate(r):
            cell = t.cell(i, c)
            cell.margin_left = cell.margin_right = Inches(pad_x)
            cell.margin_top = cell.margin_bottom = Inches(pad_y)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGB(PANEL if i == 0 else WHITE)
            tf = cell.text_frame
            tf.word_wrap = True
            p = tf.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if right[c] else PP_ALIGN.LEFT
            run = p.add_run()
            run.text = text
            style_run(run, size, MUTED if i == 0 else INK, i == 0)
            for side in ('lnL', 'lnR', 'lnT'):
                set_border(cell, side)
            set_border(cell, 'lnB', INK if i == 0 else LINE, 1 if i == 0 else 0.75)
    return gf


# ---------- layouts ----------
def cover(slide, s, meta):
    bg(slide, INK)
    rule(slide, MX, 1.6, 1.2, ACCENT, 4)
    if s.get('eyebrow'):
        textbox(slide, MX, 1.85, CW, 0.3, [s['eyebrow'].upper()], 12, ACCENT, True, spc=160)
    title = s.get('title') or meta.get('title', '')
    textbox(slide, MX, 2.25, CW * 0.85, 1.7, [title], fit([title], CW * 0.85, 1.7, 48, 30, 1.05, bold=True),
            WHITE, True, spacing=1.05, anchor=MSO_ANCHOR.BOTTOM)
    sub = s.get('subtitle') or meta.get('subtitle', '')
    if sub:
        textbox(slide, MX, 4.05, CW * 0.8, 0.8, [sub], fit([sub], CW * 0.8, 0.8, 20, 14), SOFT)
    kpi_row(slide, s.get('kpis'), 5.25, dark=True)
    textbox(slide, MX, 7.03, CW, 0.25, [meta.get('footer', '')], 9, SOFT)


def agenda(slide, s, all_slides):
    header(slide, s)
    items = s.get('bullets') or list(dict.fromkeys(
        x['section'] for x in all_slides if x.get('section') and x['layout'] not in ('cover', 'agenda')))
    cols = 1 if len(items) <= 6 else 2
    per = math.ceil(len(items) / cols)
    rh = min(0.72, (BOTTOM - TOP) / per)
    cw = (CW - 0.5 * (cols - 1)) / cols
    for i, item in enumerate(items):
        x, y = MX + (i // per) * (cw + 0.5), TOP + (i % per) * rh
        textbox(slide, x, y, 0.8, rh - 0.1, [f'{i + 1:02d}'], min(26, int(rh * 40)), ACCENT, True,
                anchor=MSO_ANCHOR.MIDDLE)
        textbox(slide, x + 0.9, y, cw - 0.9, rh - 0.1, [item], fit([item], cw - 0.9, rh - 0.1, 20, 12),
                INK, anchor=MSO_ANCHOR.MIDDLE)
        rule(slide, x, y + rh - 0.04, cw)


def chart(slide, s):
    header(slide, s)
    path = PNG / s['image']
    bw, bh = CW * 0.66, BOTTOM - TOP
    iw, ih = Image.open(path).size
    if iw / ih > 3.0:  # very wide chart: full width on top, takeaways underneath
        h = min(CW * ih / iw, bh - 1.6)
        w = h * iw / ih
        slide.shapes.add_picture(str(path), Inches(MX + (CW - w) / 2), Inches(TOP), Inches(w), Inches(h))
        bullets(slide, s.get('bullets'), MX, TOP + h + 0.3, CW, bh - h - 0.3, 16, 12)
        return
    k = min(bw / iw, bh / ih)
    w, h = iw * k, ih * k
    slide.shapes.add_picture(str(path), Inches(MX), Inches(TOP + (bh - h) / 2), Inches(w), Inches(h))
    x = MX + bw + 0.4
    bullets(slide, s.get('bullets'), x, TOP + 0.1, SW - MX - x, bh - 0.1, 17, 11)


def table_slide(slide, s):
    header(slide, s)
    y = kpi_row(slide, s.get('kpis'), TOP)
    if s.get('bullets'):  # optional lede above the table
        lede = s['bullets'][:2]
        size = fit(lede, CW, 0.7, 14, 11, 1.2, 4)
        textbox(slide, MX, y, CW, 0.7, lede, size, MUTED, gap_pt=4)
        y += 0.85
    if s.get('table'):
        table(slide, s['table'], MX, y, CW, BOTTOM - y)


def bullets_slide(slide, s):
    """Also the closing / conclusion layout: kpi tiles on top, then bullets and/or table."""
    header(slide, s)
    y = kpi_row(slide, s.get('kpis'), TOP)
    items, tbl = (s.get('bullets') or [])[:6], s.get('table')
    h = BOTTOM - y
    if items and tbl:
        bw = CW * 0.4
        bullets(slide, items, MX, y, bw, h, 16, 10)
        table(slide, tbl, MX + bw + 0.4, y, CW - bw - 0.4, h)
    elif tbl:
        table(slide, tbl, MX, y, CW, h)
    else:
        bullets(slide, items, MX, y, min(CW, 10.5), h, 20, 11)


# ---------- build + check ----------
def build(content_path):
    data = json.loads(Path(content_path).read_text(encoding='utf-8'))
    meta, slides = data.get('meta', {}), data['slides']
    missing = [s['image'] for s in slides if s['layout'] == 'chart' and not (PNG / (s.get('image') or '?')).is_file()]
    if missing:
        sys.exit(f'missing chart images in {PNG}: {missing}')
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(SW), Inches(SH)
    blank = prs.slide_layouts[6]
    footer = meta.get('footer', '')
    for n, s in enumerate(slides, 1):
        slide = prs.slides.add_slide(blank)
        layout = s['layout']
        if layout in ('cover', 'closing'):
            cover(slide, s, meta)
        else:
            bg(slide, WHITE)
            {'agenda': lambda: agenda(slide, s, slides), 'chart': lambda: chart(slide, s),
             'table': lambda: table_slide(slide, s)}.get(layout, lambda: bullets_slide(slide, s))()
            chrome(slide, s, n, len(slides), footer)
        if s.get('notes'):
            slide.notes_slide.notes_text_frame.text = s['notes']
    prs.save(OUT)
    return len(slides)


def check(path=OUT):
    prs = Presentation(path)
    W, H, bad = prs.slide_width, prs.slide_height, []
    for n, slide in enumerate(prs.slides, 1):
        for sh in slide.shapes:
            if sh.left < 0 or sh.top < 0 or sh.left + sh.width > W or sh.top + sh.height > H:
                bad.append(f'slide {n}: {sh.shape_type} {sh.name} outside slide')
            if sh.shape_type == 13:  # picture
                iw, ih = sh.image.size
                if abs(sh.width / sh.height - iw / ih) > 0.01 * iw / ih:
                    bad.append(f'slide {n}: {sh.name} aspect distorted')
                if sh.width > Inches(CW) + 1 or sh.top + sh.height > Inches(BOTTOM) + 1:
                    bad.append(f'slide {n}: {sh.name} exceeds its box')
            if sh.has_table:
                if sh.top + sum(r.height for r in sh.table.rows) > Inches(BOTTOM) + 1:
                    bad.append(f'slide {n}: table taller than content band')
    return len(prs.slides), bad


if __name__ == '__main__':
    src = sys.argv[1] if len(sys.argv) > 1 else HERE / 'content.json'
    build(src)
    n, bad = check()
    print(f'{OUT}: {n} slides from {src}')
    if bad:
        sys.exit('layout check failed:\n  ' + '\n  '.join(bad))
    print('layout check: all shapes inside the slide, pictures undistorted and within their boxes')
