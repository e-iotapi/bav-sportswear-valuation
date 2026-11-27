#!/usr/bin/env python3
"""Editable PowerPoint copy of the deck, for upload to Google Slides.

Text, tables and notes are read from the slide HTML that build_deck.py generates; chart data comes from
the same model values (build_deck module), so the .pptx and the Slides artifact always agree. Charts
are native (editable) charts; the halftone backgrounds are the deck's own SVGs rendered by headless Chrome.

Run: .venv/bin/python deliverables/slides/build_pptx.py   -> deliverables/slides/Valuing_the_Race.pptx
"""
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION, XL_TICK_LABEL_POSITION
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.util import Inches, Pt, Emu

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import build_deck as bd  # noqa: E402

OUT = HERE / 'Valuing_the_Race.pptx'
RGB = lambda h: RGBColor.from_string(h.lstrip('#').upper())
ORANGE, AMBER, INK, PAPER, CHIP, MUTED, RUST, LINE, GREY = (
    '#EE4B1F', '#FFA62A', '#16120F', '#FAF8F5', '#F2EEEA', '#5E554E', '#B8390F', '#E4DED7', '#BDB4AB')
SERIES = {'adidas': INK, 'PUMA': ORANGE, 'On': AMBER}
BODY, DOT = 'Inter Tight', 'Doto'
px = lambda v: Emu(int(v * 914400 / 144))  # 1920 px canvas -> 13.333 in slide
pt = lambda v: Pt(v / 2)                   # CSS px on the 1920 canvas -> points


# ---------- reading the generated slide HTML ----------
def txt(s):
    return html.unescape(re.sub(r'<[^>]+>', '', s)).strip()


def one(pat, s, default=''):
    m = re.search(pat, s, re.S)
    return txt(m.group(1)) if m else default


def parse(sid):
    s = bd.slides[sid]
    rows = [(cls or '', [txt(c) for c in re.findall(r'<t[hd][^>]*>(.*?)</t[hd]>', body, re.S)])
            for cls, body in re.findall(r'<tr(?: class="(\w+)")?>(.*?)</tr>', s, re.S)]
    return dict(
        eyebrow=one(r'<p class="eyebrow[^"]*"[^>]*>(.*?)</p>', s),
        title=one(r'<h2 class="title[^"]*"[^>]*>(.*?)</h2>', s),
        lede=one(r'<p class="lede[^"]*"[^>]*>(.*?)</p>', s),
        cards=[tuple(map(txt, c)) for c in re.findall(
            r'<p class="tag">(.*?)</p><h3>(.*?)</h3><p class="body">(.*?)</p>', s, re.S)],
        points=[txt(x) for x in re.findall(r'<li>(.*?)</li>', s, re.S)],
        rows=rows,
        kpis=[tuple(map(txt, k)) for k in re.findall(
            r'<p class="big">(.*?)</p><p class="label">(.*?)</p><p class="note">(.*?)</p>', s, re.S)],
        agenda=[tuple(map(txt, a)) for a in re.findall(
            r'<p class="num">(.*?)</p><div><h3>(.*?)</h3><p class="desc">(.*?)</p>', s, re.S)],
        hm=re.findall(r'<p class="(hd|c)"(?: style="([^"]*)")?>(.*?)</p>', s),
        foot=[txt(x) for x in re.findall(r'<p class="ft">(.*?)</p>', s, re.S)],
        notes=one(r'<aside>(.*?)</aside>', s),
        quote=one(r'<p class="quote[^"]*"[^>]*>(.*?)</p>', s),
        attrib=one(r'<p class="attrib[^"]*"[^>]*>(.*?)</p>', s),
        chip=one(r'<p class="chip[^"]*"[^>]*>(.*?)</p>', s),
        svg_bg=(re.search(r'<svg class="bg".*?</svg>', s, re.S) or [None])[0],
        svg_corner=(re.search(r'<svg class="corner".*?</svg>', s, re.S) or [None])[0])


# ---------- SVG -> PNG with headless Chrome ----------
TMP = Path(tempfile.mkdtemp())


def render_svg(svg, name, w, h):
    svg = re.sub(r' class="\w+"', '', svg, count=1)
    page = TMP / f'{name}.html'
    page.write_text(f'<html><body style="margin:0;background:transparent">{svg}</body></html>')
    png = TMP / f'{name}.png'
    subprocess.run(['google-chrome', '--headless', '--disable-gpu', '--hide-scrollbars',
                    '--default-background-color=00000000', f'--window-size={w},{h}',
                    f'--screenshot={png}', page.as_uri()], check=True, capture_output=True)
    return str(png)


# ---------- drawing helpers ----------
prs = Presentation()
prs.slide_width, prs.slide_height = px(1920), px(1080)
BLANK = prs.slide_layouts[6]


def bg(slide, hexcol):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = RGB(hexcol)


def text(slide, x, y, w, h, runs, size=28, color=INK, bold=False, font=BODY, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, spacing=None, line=None, fill=None):
    """runs: str, or list of paragraphs (each a str)."""
    tb = slide.shapes.add_textbox(px(x), px(y), px(w), px(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    if fill:
        tb.fill.solid()
        tb.fill.fore_color.rgb = RGB(fill)
    for i, para in enumerate([runs] if isinstance(runs, str) else runs):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line:
            p.line_spacing = line
        if spacing:
            p.space_after = pt(spacing)
        r = p.add_run()
        r.text = para
        r.font.size, r.font.bold, r.font.name = pt(size), bold, font
        r.font.color.rgb = RGB(color)
    return tb


def bullets(slide, x, y, w, items):
    tb = text(slide, x, y, w, 560, items, size=28, color=MUTED, spacing=20, line=1.25)
    for p in tb.text_frame.paragraphs:  # real bullets, not typed characters
        pPr = p._p.get_or_add_pPr()
        pPr.set('marL', str(px(32)))
        pPr.set('indent', str(-px(32)))
        bu = pPr.makeelement('{http://schemas.openxmlformats.org/drawingml/2006/main}buChar', {'char': '•'})
        pPr.append(bu)


def rule(slide, x, y, w, color, thick):
    r = slide.shapes.add_shape(1, px(x), px(y), px(w), px(thick))
    r.fill.solid()
    r.fill.fore_color.rgb = RGB(color)
    r.line.fill.background()


PAGE = [0]


def content_slide(d, corner_png):
    PAGE[0] += 1
    s = prs.slides.add_slide(BLANK)
    bg(s, PAPER)
    s.shapes.add_picture(corner_png, px(1560), 0, px(360), px(360))
    text(s, 128, 128, 1300, 40, d['eyebrow'].upper(), size=24, color=RUST, bold=True)
    text(s, 128, 176, 1300, 170, d['title'], size=72, bold=True, line=0.95)
    if d['foot']:
        text(s, 128, 976, 1500, 40, d['foot'][0], size=24, color=MUTED)
    text(s, 1692, 976, 100, 40, str(PAGE[0]), size=24, color=RUST, bold=True, align=PP_ALIGN.RIGHT)
    s.notes_slide.notes_text_frame.text = d['notes']
    return s


def table(s, rows, y, widths, size=32):
    n, m = len(rows), len(rows[0][1])
    shape = s.shapes.add_table(n, m, px(128), px(y), px(1664), px(72 * n))
    t = shape.table
    for j, w in enumerate(widths):
        t.columns[j].width = px(1664 * w / 100)
    for i, (cls, cells) in enumerate(rows):
        for j, c in enumerate(cells):
            cell = t.cell(i, j)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGB(INK if i == 0 else CHIP if cls == 'median' else PAPER)
            cell.margin_left = cell.margin_right = px(16)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.RIGHT if j else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = c
            r.font.size, r.font.name = pt(size), BODY
            r.font.bold = i == 0 or cls == 'median'
            r.font.color.rgb = RGB(PAPER if i == 0 else INK)
    return shape


def style_chart(ch, legend=True, pct=False):
    ch.font.size, ch.font.name = pt(24), BODY
    ch.font.color.rgb = RGB(MUTED)
    ch.has_legend = legend
    if legend:
        ch.legend.position = XL_LEGEND_POSITION.TOP
        ch.legend.include_in_layout = False
    va = ch.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = RGB(LINE)
    va.format.line.fill.background()
    if pct:
        va.tick_labels.number_format, va.tick_labels.number_format_is_linked = '0%', False
    ca = ch.category_axis
    ca.format.line.color.rgb = RGB(INK)
    ca.has_major_gridlines = False


def column_chart(s, cats, series, lo, hi):
    cd = CategoryChartData()
    cd.categories = cats
    for co, vals in series.items():
        cd.add_series(co, [x / 100 for x in vals])
    ch = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, px(728), px(400), px(1064), px(540), cd).chart
    style_chart(ch, pct=True)
    ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = lo / 100, hi / 100
    ch.category_axis.tick_label_position = XL_TICK_LABEL_POSITION.LOW  # low: labels below the plot even when bars go negative
    ch.plots[0].gap_width, ch.plots[0].overlap = 60, 0
    for ser, co in zip(ch.series, series):
        ser.format.fill.solid()
        ser.format.fill.fore_color.rgb = RGB(SERIES[co])


# ---------- build ----------
D = {sid: parse(sid) for sid in bd.ORDER}
corner = render_svg(D['agenda']['svg_corner'], 'corner', 360, 360)

for sid in bd.ORDER:
    d = D[sid]
    if sid in ('cover', 'closing', 'quote'):
        PAGE[0] += 1
        s = prs.slides.add_slide(BLANK)
        bg(s, ORANGE if sid != 'quote' else INK)
        s.shapes.add_picture(render_svg(d['svg_bg'], sid, 1920, 1080), 0, 0, px(1920), px(1080))
        s.notes_slide.notes_text_frame.text = d['notes']
        if sid == 'cover':
            text(s, 280, 250, 1500, 420, ['VALUING', 'THE RACE*'], size=220, bold=True, font=DOT, line=0.9)
            text(s, 280, 700, 1100, 64, d['chip'], size=44, fill=CHIP)
        elif sid == 'closing':
            text(s, 128, 300, 1664, 340, 'Q&A*', size=360, bold=True, font=DOT, align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE)
            text(s, 560, 690, 800, 64, d['chip'], size=44, fill=CHIP, align=PP_ALIGN.CENTER)
        else:
            text(s, 128, 330, 1400, 260, d['quote'], size=72, color=PAPER, line=1.05)
            text(s, 128, 640, 1400, 50, d['attrib'], size=32, color=AMBER, bold=True)
        if len(d['foot']) == 2:
            text(s, 128, 976, 1100, 40, d['foot'][0], size=24)
            text(s, 1292, 976, 500, 40, d['foot'][1], size=24, align=PP_ALIGN.RIGHT)
        continue

    s = content_slide(d, corner)
    if sid == 'agenda':
        for k, (num, h, desc) in enumerate(d['agenda']):
            x, y = 128 + (k % 2) * 868, 420 + (k // 2) * 160
            rule(s, x, y, 796, LINE, 2)
            text(s, x, y + 28, 96, 70, num, size=56, color=ORANGE, bold=True)
            text(s, x + 128, y + 28, 668, 56, h, size=44, bold=True)
            text(s, x + 128, y + 90, 668, 40, desc, size=28, color=MUTED)
    elif d['kpis']:
        for k, (big, label, note) in enumerate(d['kpis']):
            x = 128 + k * 571
            rule(s, x, 560, 523, INK, 3)
            text(s, x, 590, 523, 150, big, size=140, color=ORANGE, bold=True)
            text(s, x, 760, 523, 44, label, size=32, bold=True)
            text(s, x, 812, 523, 90, note, size=24, color=MUTED, line=1.2)
    elif d['cards']:
        text(s, 128, 380, 1100, 100, d['lede'], size=32, color=MUTED, line=1.2)
        for k, (tag, h, body) in enumerate(d['cards']):
            x = 128 + k * 571
            rule(s, x, 600, 523, ORANGE, 6)
            text(s, x, 634, 523, 36, tag.upper(), size=24, color=RUST, bold=True)
            text(s, x, 680, 523, 44, h, size=32, bold=True)
            text(s, x, 732, 523, 200, body, size=28, color=MUTED, line=1.2)
    elif d['rows']:
        table(s, d['rows'], 420, [int(w) for w in re.findall(r'width:(\d+)%', bd.slides[sid])])
    if d['points']:
        bullets(s, 128, 420, 520, d['points'])

    if sid == 'revenue':
        cd = CategoryChartData()
        cd.categories = bd.YRS
        for co, vals in bd.rev.items():
            cd.add_series(co, vals)
        ch = s.shapes.add_chart(XL_CHART_TYPE.LINE_MARKERS, px(728), px(400), px(1064), px(540), cd).chart
        style_chart(ch)
        ch.value_axis.minimum_scale, ch.value_axis.maximum_scale = 0, 500
        for ser, co in zip(ch.series, bd.rev):
            ser.smooth = False
            ser.format.line.color.rgb = RGB(SERIES[co])
            ser.format.line.width = pt(6)
            ser.marker.format.fill.solid()
            ser.marker.format.fill.fore_color.rgb = RGB(SERIES[co])
            ser.marker.format.line.color.rgb = RGB(SERIES[co])
            last = ser.points[len(bd.YRS) - 1].data_label
            last.has_text_frame = False
            last.number_format, last.number_format_is_linked = '0', False
            last.show_value, last.position = True, XL_LABEL_POSITION.RIGHT
            last.font.bold, last.font.size = True, pt(24)
    elif sid == 'margins':
        column_chart(s, bd.YRS, bd.mg, -20, 20)
    elif sid == 'roic':
        column_chart(s, bd.YRS[1:], bd.ro, -5, 35)
    elif sid == 'peers':
        rows = bd.peers + [('Peer median', bd.v('RELATIVE', 'L11'))]
        rows.sort(key=lambda t: t[1])  # bar charts draw bottom-up: smallest first puts the largest on top
        cd = CategoryChartData()
        cd.categories = [n for n, _ in rows]
        cd.add_series('EV/EBITDA', [x for _, x in rows])
        ch = s.shapes.add_chart(XL_CHART_TYPE.BAR_CLUSTERED, px(728), px(380), px(1064), px(560), cd).chart
        style_chart(ch, legend=False)
        ch.value_axis.visible = False
        ch.value_axis.has_major_gridlines = False
        ch.plots[0].gap_width = 40
        pl = ch.plots[0]
        pl.has_data_labels = True
        pl.data_labels.number_format, pl.data_labels.number_format_is_linked = '0.0"x"', False
        pl.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
        pl.data_labels.font.bold, pl.data_labels.font.color.rgb = True, RGB(INK)
        ch.category_axis.tick_labels.font.color.rgb = RGB(INK)
        for k, (n, _) in enumerate(rows):
            f = ch.series[0].points[k].format.fill
            f.solid()
            f.fore_color.rgb = RGB(INK if n == 'Peer median' else ORANGE if '2026E' in n else GREY)
    elif sid == 'sens':
        cells = d['hm']
        cols = 6
        t = s.shapes.add_table(len(cells) // cols, cols, px(728), px(400), px(1064), px(76 * 6)).table
        t.columns[0].width = px(214)
        for j in range(1, cols):
            t.columns[j].width = px(170)
        for k, (kind, style, val) in enumerate(cells):
            c = t.cell(k // cols, k % cols)
            st = dict(re.findall(r'([\w-]+):([^;]+)', style or ''))
            c.fill.solid()
            c.fill.fore_color.rgb = RGB(st.get('background', PAPER))
            p = c.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER
            r = p.add_run()
            r.text = txt(val)
            base = st.get('border-color') == INK
            r.font.size, r.font.name = pt(28 if kind == 'c' else 24), BODY
            r.font.bold = kind == 'hd' or base
            r.font.underline = base
            r.font.color.rgb = RGB(st.get('color', INK))
        text(s, 728, 880, 1064, 36, one(r'<p class="axt">(.*?)</p>', bd.slides[sid]).replace(
            'outlined, bold', 'bold, underlined'), size=24, color=MUTED)

prs.core_properties.title = 'Valuing the Race: adidas, PUMA, On'
prs.save(OUT)
shutil.rmtree(TMP)
print(OUT, len(prs.slides._sldIdLst), 'slides')
