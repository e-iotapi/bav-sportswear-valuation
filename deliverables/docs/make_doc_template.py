#!/usr/bin/env python3
"""Document template in the "Valuing the race" slide style, built to import cleanly into Google Docs.

Writes, next to this script:
  BAV_Doc_Template.docx  sample document with every element (upload to Drive, open with Google Docs)
  BAV_Doc_Template.dotx  the same file as a Word template
  cover_band.png, dots.png  the two graphics (halftone track band, corner dots)

Google Docs rules this file follows (Docs drops or changes anything else on import):
  * Fonts: Montserrat (headings, labels, numbers) + Lato (body). Both are in the Google Docs font list.
    Only Regular/Bold/Italic are used, so no weight-specific family names are needed.
  * Every run carries its own font, size and colour: Docs drops custom paragraph styles.
  * Labels are typed in capitals: Docs has no all-caps or letter-spacing formatting.
  * Graphics are inline images: Docs positions floating images unreliably.
  * Shaded boxes (KPIs, takeaway) are table cells: Docs drops shading behind text.

The helpers (new_doc, h1, h2, label, body, kpis, table, figure, callout, quote) are importable,
so a build script can write a real document in this style.
Run: .venv/bin/python deliverables/docs/make_doc_template.py
"""
import math
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
HEAD, BODY = 'Montserrat', 'Lato'
INK, ORANGE, AMBER, PINK, RUST, MUTED = '16120F', 'EE4B1F', 'FFA62A', 'E45AA9', 'B8390F', '5E554E'
LINE, CHIP, PAPER = 'E4DED7', 'F2EEEA', 'FAF8F5'
TEXT_W = 16.4  # cm between the 2.3 cm margins on A4


# ---------------------------------------------------------------- XML helpers

def fmt(x, face=BODY, size=10.5, bold=False, italic=False, color=INK):
    """Font on a run or a style. Runs always get it directly (Docs keeps run formatting)."""
    f = x.font
    f.name, f.size, f.bold, f.italic = face, Pt(size), bold, italic
    f.color.rgb = RGBColor.from_string(color)
    rpr = x.element.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.insert(0, rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), face)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        rf.attrib.pop(qn(a), None)
    return x


def run(p, text, **kw):
    return fmt(p.add_run(text), **kw)


def pborder(p, side, color, size, val='single', space=6):
    ppr = p._p.get_or_add_pPr()
    box = ppr.find(qn('w:pBdr'))
    if box is None:
        box = OxmlElement('w:pBdr')
        ppr.append(box)
    b = OxmlElement(f'w:{side}')
    for k, v in (('val', val), ('sz', size), ('space', space), ('color', color)):
        b.set(qn(f'w:{k}'), str(v))
    box.append(b)


def shade(cell, hexcolor):
    sh = OxmlElement('w:shd')
    for k, v in (('val', 'clear'), ('color', 'auto'), ('fill', hexcolor)):
        sh.set(qn(f'w:{k}'), v)
    cell._tc.get_or_add_tcPr().append(sh)


def cell_borders(cell, **sides):  # side=(color, eighths of a point); missing sides get no border
    box = OxmlElement('w:tcBorders')
    for side in ('top', 'left', 'bottom', 'right'):
        b = OxmlElement(f'w:{side}')
        spec = sides.get(side)
        b.set(qn('w:val'), 'single' if spec else 'nil')
        if spec:
            b.set(qn('w:sz'), str(spec[1]))
            b.set(qn('w:color'), spec[0])
        box.append(b)
    cell._tc.get_or_add_tcPr().append(box)


def cell_pad(table, top=80, side=140):  # twentieths of a point
    mar = OxmlElement('w:tblCellMar')
    for s, v in (('top', top), ('left', side), ('bottom', top), ('right', side)):
        e = OxmlElement(f'w:{s}')
        e.set(qn('w:w'), str(v))
        e.set(qn('w:type'), 'dxa')
        mar.append(e)
    table._tbl.tblPr.append(mar)


def page_field(r):
    for kind, text in (('begin', None), (None, 'PAGE'), ('end', None)):
        el = OxmlElement('w:fldChar' if kind else 'w:instrText')
        if kind:
            el.set(qn('w:fldCharType'), kind)
        else:
            el.set(qn('xml:space'), 'preserve')
            el.text = text
        r._r.append(el)


def spacing(p, before=0, after=8, line=1.25):
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.line_spacing = Pt(before), Pt(after), line
    return p


# ---------------------------------------------------------------- graphics (same motif as the slides)

def _plt():
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    return plt


def cover_band(path, w_cm=TEXT_W, h_cm=8.2):
    """Orange halftone running track, as on the cover slide."""
    plt = _plt()
    W, H = 1920, 1920 * h_cm / w_cm
    fig = plt.figure(figsize=(w_cm / 2.54, h_cm / 2.54), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, W)
    ax.set_ylim(H, 0)
    ax.axis('off')
    ax.add_patch(plt.Rectangle((0, 0), W, H, color='#' + ORANGE, lw=0))
    pt = fig.get_figwidth() * 72 / W  # points per unit
    s = lambda r: (2 * r * pt) ** 2
    small = [(x, y) for x in range(6, W, 12) for y in range(6, int(H) + 12, 12)]
    ax.scatter(*zip(*small), s=s(1.8), c='#' + PINK, alpha=0.6, lw=0)
    cx, cy, rx, ry, rot = 1300, H * 0.58, 1100, 470, math.radians(-12)
    bands = {3.5: [], 7: [], 10.5: []}
    for x in range(12, W, 24):
        for y in range(12, int(H) + 24, 24):
            dx, dy = x - cx, y - cy
            u = dx * math.cos(rot) + dy * math.sin(rot)
            v = -dx * math.sin(rot) + dy * math.cos(rot)
            e = math.hypot(u / rx, v / ry)
            r = 10.5 if 0.55 <= e < 0.68 else 7 if 0.68 <= e < 0.83 else 3.5 if 0.83 <= e < 1.0 else None
            if r:
                bands[r].append((x, y))
    for r, col in ((3.5, '#FF9F24'), (7, '#' + AMBER), (10.5, '#FFB035')):
        if bands[r]:
            ax.scatter(*zip(*bands[r]), s=s(r), c=col, lw=0)
    for e in (0.755, 0.915):  # dotted lane lines
        t = [i / 400 * 2 * math.pi for i in range(401)]
        xs = [cx + e * (rx * math.cos(a) * math.cos(rot) - ry * math.sin(a) * math.sin(rot)) for a in t]
        ys = [cy + e * (rx * math.cos(a) * math.sin(rot) + ry * math.sin(a) * math.cos(rot)) for a in t]
        ax.plot(xs, ys, color='#FFE0A6', lw=1.6, ls=(0, (0.1, 3.2)), dash_capstyle='round')
    fig.savefig(path)
    plt.close(fig)


def dots_png(path):
    """Corner cluster: quarter-discs of dots, small pink outside, larger orange inside."""
    plt = _plt()
    fig = plt.figure(figsize=(3.6, 3.6), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 360)
    ax.set_ylim(360, 0)
    ax.axis('off')
    for x in range(10, 360, 20):
        for y in range(10, 360, 20):
            d = math.hypot(360 - x, y)
            r, c = (8.5, ORANGE) if d < 130 else (5, ORANGE) if d < 230 else (2.2, PINK) if d < 340 else (0, None)
            if r:
                ax.add_patch(plt.Circle((x, y), r, color='#' + c, lw=0))
    fig.savefig(path, transparent=True)
    plt.close(fig)


# ---------------------------------------------------------------- document

def new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.3)
    sec.top_margin, sec.bottom_margin = Cm(2.4), Cm(2.2)
    sec.header_distance = sec.footer_distance = Cm(1.0)
    st = doc.styles
    # Styles help Word users; Docs maps Title/Subtitle/Heading 1-3 and keeps the run formatting below.
    fmt(st['Normal'], BODY, 10.5)
    st['Normal'].paragraph_format.space_after = Pt(8)
    st['Normal'].paragraph_format.line_spacing = 1.25
    for name, face, size, color in (('Title', HEAD, 36, INK), ('Subtitle', BODY, 13, MUTED),
                                    ('Heading 1', HEAD, 17, INK), ('Heading 2', HEAD, 12, INK),
                                    ('Heading 3', HEAD, 8, RUST)):
        s = st[name]
        fmt(s, face, size, bold=name != 'Subtitle', color=color)
        ppr = s.element.get_or_add_pPr()
        for child in ppr.findall(qn('w:pBdr')):  # the default Title has a rule
            ppr.remove(child)
        rpr = s.element.get_or_add_rPr()
        for child in rpr.findall(qn('w:spacing')) + rpr.findall(qn('w:caps')):
            rpr.remove(child)
    for name in ('List Bullet', 'List Number', 'Caption', 'Quote'):
        fmt(st[name], BODY, 10.5)
    return doc


def header_footer(doc, left_text):
    sec = doc.sections[0]
    sec.different_first_page_header_footer = True
    hp = sec.header.paragraphs[0]
    hp.style = doc.styles['Normal']  # the Header/Footer styles carry centre tabs that hijack '\t'
    hp.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    run(hp, left_text, face=HEAD, size=7.5, color=MUTED)
    hp.add_run('\t').add_picture(str(HERE / 'dots.png'), width=Cm(1.1))
    spacing(hp, 0, 0, 1.0)
    pborder(hp, 'bottom', LINE, 4, space=4)
    fp = sec.footer.paragraphs[0]
    fp.style = doc.styles['Normal']
    fp.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    run(fp, 'BUSINESS ANALYSIS & VALUATION', face=HEAD, size=7, bold=True, color=MUTED)
    fp.add_run('\t')
    page_field(run(fp, '', face=HEAD, size=9, bold=True, color=ORANGE))
    spacing(fp, 0, 0, 1.0)


def body(doc, text, after=8):
    p = doc.add_paragraph()
    run(p, text)
    return spacing(p, 0, after)


def label(doc, text, color=RUST, after=3):
    """Small capitals label, like the slide eyebrows. Typed in capitals for Docs."""
    p = doc.add_paragraph(style='Heading 3')
    run(p, text.upper(), face=HEAD, size=8, bold=True, color=color)
    return spacing(p, 10, after, 1.1)


def h1(doc, num, text, new_page=False):
    p = doc.add_paragraph(style='Heading 1')
    p.paragraph_format.page_break_before = new_page
    p.paragraph_format.keep_with_next = True
    run(p, f'{num:02d}  ', face=HEAD, size=17, bold=True, color=ORANGE)
    run(p, text, face=HEAD, size=17, bold=True)
    pborder(p, 'bottom', ORANGE, 12, 'dotted', 8)
    return spacing(p, 22, 12, 1.1)


def h2(doc, text):
    p = doc.add_paragraph(style='Heading 2')
    p.paragraph_format.keep_with_next = True
    run(p, text, face=HEAD, size=12, bold=True)
    return spacing(p, 14, 5, 1.1)


def bullets(doc, items):
    for t in items:
        p = doc.add_paragraph(style='List Bullet')
        run(p, t)
        spacing(p, 0, 3)


def cover(doc, title_lines, subtitle, chip, meta):
    cover_band(HERE / 'cover_band.png')
    p = doc.add_paragraph()
    p.add_run().add_picture(str(HERE / 'cover_band.png'), width=Cm(TEXT_W))
    spacing(p, 0, 26, 1.0)
    lab = doc.add_paragraph()
    run(lab, chip.upper(), face=HEAD, size=8.5, bold=True, color=RUST)
    spacing(lab, 0, 8, 1.0)
    for line in title_lines:
        t = doc.add_paragraph(style='Title')
        run(t, line, face=HEAD, size=36, bold=True)
        spacing(t, 0, 0, 1.0)
    s = doc.add_paragraph(style='Subtitle')
    run(s, subtitle, size=13, color=MUTED)
    spacing(s, 10, 120, 1.2)
    t = doc.add_table(rows=1, cols=len(meta))
    for cell, (k, v) in zip(t.rows[0].cells, meta):
        cell_borders(cell, top=(INK, 8))
        a = cell.paragraphs[0]
        run(a, k.upper(), face=HEAD, size=7, bold=True, color=RUST)
        spacing(a, 6, 2, 1.0)
        b = cell.add_paragraph()
        run(b, v, size=9.5)
        spacing(b, 0, 0, 1.1)


def kpis(doc, items):
    """Key-figure row echoing the big-number slide: [(value, label, note)]."""
    t = doc.add_table(rows=1, cols=len(items))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_pad(t, 100, 0)
    for cell, (big, lab, note) in zip(t.rows[0].cells, items):
        cell_borders(cell, top=(INK, 12))
        p = cell.paragraphs[0]
        run(p, big, face=HEAD, size=24, bold=True, color=ORANGE)
        spacing(p, 4, 0, 1.0)
        p2 = cell.add_paragraph()
        run(p2, lab, face=HEAD, size=8.5, bold=True)
        spacing(p2, 4, 0, 1.1)
        p3 = cell.add_paragraph()
        run(p3, note, size=8, color=MUTED)
        spacing(p3, 0, 0, 1.1)
    spacing(doc.add_paragraph(), 0, 4, 1.0)


def callout(doc, lab, text):
    """Grey takeaway box with an orange left edge."""
    t = doc.add_table(rows=1, cols=1)
    cell_pad(t, 120, 200)
    cell = t.rows[0].cells[0]
    shade(cell, CHIP)
    cell_borders(cell, left=(ORANGE, 36))
    p = cell.paragraphs[0]
    run(p, lab.upper(), face=HEAD, size=7.5, bold=True, color=RUST)
    spacing(p, 0, 3, 1.0)
    p2 = cell.add_paragraph()
    run(p2, text, size=11)
    spacing(p2, 0, 0, 1.25)
    spacing(doc.add_paragraph(), 0, 4, 1.0)


def quote(doc, text, who):
    p = doc.add_paragraph()
    run(p, '“', face=HEAD, size=30, bold=True, color=ORANGE)
    spacing(p, 8, 0, 0.8)
    q = doc.add_paragraph()
    run(q, text, size=13, italic=True)
    spacing(q, 0, 4, 1.3)
    w = doc.add_paragraph()
    run(w, '— ' + who, face=HEAD, size=8, bold=True, color=RUST)
    spacing(w, 0, 12, 1.0)


def caption(doc, head, rest, before=4, after=12):
    c = doc.add_paragraph(style='Caption')
    run(c, head + ' ', face=HEAD, size=8, bold=True)
    run(c, rest, size=8.5, color=MUTED)
    return spacing(c, before, after, 1.2)


def table(doc, head, rest, header, rows, widths=None, numeric_from=1, summary_last=False, source=None):
    """Ink header row, hairline rows, optional shaded summary row; numbers right-aligned."""
    caption(doc, head, rest, 6, 4)
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_pad(t, 60, 110)
    for i, row in enumerate([header] + rows):
        last = summary_last and i == len(rows)
        for j, val in enumerate(row):
            cell = t.rows[i].cells[j]
            if widths:
                cell.width = Cm(widths[j])
            p = cell.paragraphs[0]
            spacing(p, 0, 0, 1.1)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j >= numeric_from else WD_ALIGN_PARAGRAPH.LEFT
            if i == 0:
                shade(cell, INK)
                cell_borders(cell)
                run(p, str(val), face=HEAD, size=8, bold=True, color=PAPER)
            else:
                if last:
                    shade(cell, CHIP)
                cell_borders(cell, bottom=(LINE, 6))
                run(p, str(val), size=9, bold=last)
    if source:
        s = doc.add_paragraph()
        run(s, source, size=8, color=MUTED)
        spacing(s, 4, 12, 1.1)


def figure(doc, image, head, rest, width_cm=TEXT_W):
    p = doc.add_paragraph()
    p.add_run().add_picture(str(image), width=Cm(width_cm))
    spacing(p, 4, 0, 1.0)
    caption(doc, head, rest)


# ---------------------------------------------------------------- sample document (placeholders only)

def sample():
    dots_png(HERE / 'dots.png')
    doc = new_doc()
    header_footer(doc, 'adidas · PUMA · On — Equity valuation')
    cover(doc, ['Valuing', 'the race*'], 'Business analysis and equity valuation of three sportswear companies',
          'adidas AG · PUMA SE · On Holding AG',
          [('Course', 'Business Analysis & Valuation'), ('Group', '[Group name]'),
           ('Valuation date', '[Date]'), ('Submitted', '[Date]')])

    h1(doc, 1, 'Executive summary', new_page=True)
    body(doc, '[Two or three short paragraphs. State the recommendation first, then the value range, then the '
              'two or three reasons that drive it. Body text is Lato 10.5 pt with 1.25 line spacing.]')
    kpis(doc, [('€XXbn', '[Equity value]', '[DCF base case]'), ('X.X%', '[WACC]', '[CAPM inputs, section 6]'),
               ('+XX%', '[Upside vs price]', '[Close on valuation date]')])
    callout(doc, 'Key takeaway', '[One sentence the reader should remember from this section.]')

    h1(doc, 2, 'Industry and strategy')
    h2(doc, 'Subsection heading')
    body(doc, '[Heading 2 opens a subsection. The small orange capitals below label a run of related paragraphs.]')
    label(doc, 'Label heading')
    body(doc, '[Body paragraph.]')
    bullets(doc, ['[Bulleted point, one idea per line]', '[Second point]', '[Third point]'])
    quote(doc, '[A quotation from management or an analyst that sets up the next part of the argument.]',
          '[Name, role, source, year]')

    h1(doc, 3, 'Financial analysis')
    fig = ROOT / 'deliverables' / 'report' / 'figures' / 'fig01_indexed_revenue.png'
    if fig.exists():
        figure(doc, fig, 'Figure 1.', '[Caption: what the chart shows, then the source.]')
    table(doc, 'Table 1.', '[Peer snapshot: caption above the table]',
          ['Company', 'Revenue FY25', 'EBIT margin', 'ROIC', 'EV/EBITDA'],
          [['adidas AG', '€XX.Xbn', 'X.X%', 'X.X%', 'X.Xx'], ['PUMA SE', '€X.Xbn', 'X.X%', 'X.X%', 'X.Xx'],
           ['On Holding AG', 'CHF X.Xbn', 'X.X%', 'X.X%', 'X.Xx'], ['Peer median', '—', 'X.X%', 'X.X%', 'X.Xx']],
          widths=[5.2, 3, 2.8, 2.6, 2.8], summary_last=True,
          source='Source: [annual reports, page; market data as of the valuation date]. Placeholder values.')

    h1(doc, 4, 'References')
    ref = body(doc, '[Author, A. (Year). Title. Publisher. URL — APA 7, hanging indent.]')
    ref.paragraph_format.left_indent, ref.paragraph_format.first_line_indent = Cm(1), Cm(-1)

    out = HERE / 'BAV_Doc_Template.docx'
    doc.core_properties.title = 'BAV Sportswear Valuation — document template'
    doc.save(out)
    dotx = HERE / 'BAV_Doc_Template.dotx'
    with zipfile.ZipFile(out) as zin, zipfile.ZipFile(dotx, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == '[Content_Types].xml':
                data = data.replace(b'wordprocessingml.document.main+xml', b'wordprocessingml.template.main+xml')
            zout.writestr(item, data)
    xml = zipfile.ZipFile(out).read('word/document.xml')
    assert b'w:caps' not in xml and b'wp:anchor' not in xml, 'Docs-unsafe formatting slipped in'
    print(out, dotx, sep='\n')


if __name__ == '__main__':
    sample()
