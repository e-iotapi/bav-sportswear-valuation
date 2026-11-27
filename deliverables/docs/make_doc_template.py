#!/usr/bin/env python3
"""Document template in the "Valuing the race" slide style, built to import cleanly into Google Docs.

Writes, next to this script:
  BAV_Doc_Template.docx  sample document with every element (upload to Drive, open with Google Docs)
  BAV_Doc_Template.dotx  the same file as a Word template
  ramp.png               the one graphic: a strip of growing dots (the slides' halftone, reduced);
                         the page header repeats it as text bullets

Google Docs rules this file follows (Docs drops or changes anything else on import):
  * Fonts: Doto (cover title and section headings, as on the slides), Montserrat (subheadings, labels,
    numbers) and Lato (body). All three are Google Fonts; pick Doto once under Fonts > More fonts if a copy
    of Docs shows it in another face.
    Only Regular/Bold/Italic are used, so no weight-specific family names are needed.
  * Every run carries its own font, size and colour: Docs drops custom paragraph styles.
  * Labels are typed in capitals: Docs has no all-caps or letter-spacing formatting.
  * Graphics are inline images: Docs positions floating images unreliably.
  * Shaded boxes (takeaway, summary row) are table cells: Docs drops shading behind text.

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
HEAD, BODY, DOT = 'Montserrat', 'Lato', 'Doto'  # Doto: the slides' dot-matrix face, large sizes only
INK, ORANGE, AMBER, PINK, RUST, MUTED = '16120F', 'E0301E', 'C28A00', 'E45AA9', 'B8390F', '5E554E'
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


# ---------------------------------------------------------------- graphic: the dot ramp (the slides' halftone, reduced to one line)

def dot_ramp(path, w_cm, h_cm, rows=1, grow=1.6):
    """A strip of dots that grow left to right, like a halftone fading in: pink specks, then orange."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(w_cm / 2.54, h_cm / 2.54), dpi=400)
    ax = fig.add_axes([0, 0, 1, 1])
    step = h_cm / rows
    ax.set_xlim(0, w_cm)
    ax.set_ylim(-0.15 * h_cm, 1.15 * h_cm)  # breathing room: some renderers crop dots touching the edge
    ax.axis('off')
    n = int(w_cm / step)
    pt_per_cm = 72 / 2.54
    for i in range(n):
        t = (i / (n - 1)) ** grow  # 0 -> 1, slow start
        r = step * (0.08 + 0.38 * t)
        col = '#' + (PINK if t < 0.12 else ORANGE)
        xs = [step * (i + 0.5)] * rows
        ys = [step * (k + 0.5) for k in range(rows)]
        ax.scatter(xs, ys, s=(2 * r * pt_per_cm) ** 2, c=col, lw=0)
    fig.savefig(path, transparent=True)
    plt.close(fig)


# ---------------------------------------------------------------- document

def new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin = sec.right_margin = Cm(2.3)
    sec.top_margin, sec.bottom_margin = Cm(2.4), Cm(2.2)
    sec.header_distance = sec.footer_distance = Cm(1.1)
    st = doc.styles
    # Styles help Word users; Docs maps Title/Subtitle/Heading 1-3 and keeps the run formatting below.
    fmt(st['Normal'], BODY, 10.5)
    st['Normal'].paragraph_format.space_after = Pt(8)
    st['Normal'].paragraph_format.line_spacing = 1.3
    for name, face, size, color in (('Title', DOT, 44, INK), ('Subtitle', BODY, 12, MUTED),
                                    ('Heading 1', DOT, 22, INK), ('Heading 2', HEAD, 11.5, INK),
                                    ('Heading 3', HEAD, 7.5, RUST)):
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


def header_footer(doc, left_text, right_text):
    sec = doc.sections[0]
    sec.different_first_page_header_footer = True
    hp = sec.header.paragraphs[0]
    hp.style = doc.styles['Normal']  # the Header/Footer styles carry centre tabs that hijack '\t'
    hp.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    for i, size in enumerate((5, 6, 7.5, 9, 10.5, 12)):  # the dot ramp as text, so Docs keeps it crisp
        run(hp, '•', face=HEAD, size=size, color=PINK if i < 2 else ORANGE)
    run(hp, '   ' + left_text, face=HEAD, size=7, color=MUTED)
    run(hp, '\t' + right_text, face=HEAD, size=7, color=MUTED)
    spacing(hp, 0, 0, 1.3)
    fp = sec.footer.paragraphs[0]
    fp.style = doc.styles['Normal']
    fp.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    run(fp, 'Business Analysis & Valuation', size=7.5, color=MUTED)
    fp.add_run('\t')
    page_field(run(fp, '', face=HEAD, size=8, bold=True))
    spacing(fp, 0, 0, 1.0)
    pborder(fp, 'top', LINE, 4, space=6)


def body(doc, text, after=8):
    p = doc.add_paragraph()
    run(p, text)
    return spacing(p, 0, after, 1.3)


def label(doc, text, color=RUST, before=10, after=3):
    """Small capitals label, like the slide eyebrows. Typed in capitals for Docs."""
    p = doc.add_paragraph(style='Heading 3')
    run(p, text.upper(), face=HEAD, size=7.5, bold=True, color=color)
    return spacing(p, before, after, 1.1)


def h1(doc, num, text, new_page=False):
    """Section opener: hairline rule, small orange section label, then the heading."""
    lab = doc.add_paragraph()
    lab.paragraph_format.page_break_before = new_page
    lab.paragraph_format.keep_with_next = True
    pborder(lab, 'top', INK, 6, space=10)
    run(lab, f'SECTION {num}', face=HEAD, size=7.5, bold=True, color=ORANGE)
    spacing(lab, 18, 4, 1.0)
    p = doc.add_paragraph(style='Heading 1')
    p.paragraph_format.keep_with_next = True
    run(p, text.upper(), face=DOT, size=22, bold=True)  # dot type reads best in capitals, as on the slides
    return spacing(p, 0, 10, 1.05)


def h2(doc, text):
    p = doc.add_paragraph(style='Heading 2')
    p.paragraph_format.keep_with_next = True
    run(p, text, face=HEAD, size=11.5, bold=True)
    return spacing(p, 12, 4, 1.15)


def bullets(doc, items):
    for t in items:
        p = doc.add_paragraph(style='List Bullet')
        run(p, t)
        spacing(p, 0, 3, 1.3)


def cover(doc, kicker, date, title_lines, subtitle, meta):
    dot_ramp(HERE / 'ramp.png', TEXT_W, 0.55, rows=2)
    top = doc.add_paragraph()
    top.paragraph_format.tab_stops.add_tab_stop(Cm(TEXT_W), WD_TAB_ALIGNMENT.RIGHT)
    pborder(top, 'top', INK, 12, space=8)
    run(top, kicker.upper(), face=HEAD, size=7.5, bold=True)
    run(top, '\t' + date, face=HEAD, size=7.5, color=MUTED)
    spacing(top, 0, 150, 1.0)
    for line in title_lines:
        t = doc.add_paragraph(style='Title')
        run(t, line.upper(), face=DOT, size=44, bold=True)
        spacing(t, 0, 0, 0.95)
    s = doc.add_paragraph(style='Subtitle')
    run(s, subtitle, size=12, color=MUTED)
    spacing(s, 12, 18, 1.3)
    r = doc.add_paragraph()
    r.add_run().add_picture(str(HERE / 'ramp.png'), width=Cm(TEXT_W))
    spacing(r, 0, 230, 1.0)
    t = doc.add_table(rows=1, cols=len(meta))
    cell_pad(t, 0, 0)
    for cell, (k, v) in zip(t.rows[0].cells, meta):
        cell_borders(cell, top=(LINE, 6))
        a = cell.paragraphs[0]
        run(a, k.upper(), face=HEAD, size=6.5, bold=True, color=MUTED)
        spacing(a, 8, 2, 1.0)
        b = cell.add_paragraph()
        run(b, v, size=9.5)
        spacing(b, 0, 0, 1.2)


def kpis(doc, items):
    """Key-figure row echoing the big-number slide: [(value, label, note)]."""
    t = doc.add_table(rows=1, cols=len(items))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_pad(t, 60, 0)
    for cell, (big, lab, note) in zip(t.rows[0].cells, items):
        cell_borders(cell, top=(ORANGE, 12))
        a = cell.paragraphs[0]
        run(a, lab.upper(), face=HEAD, size=6.5, bold=True, color=MUTED)
        spacing(a, 6, 2, 1.0)
        p = cell.add_paragraph()
        run(p, big, face=HEAD, size=20, bold=True)
        spacing(p, 0, 0, 1.0)
        p3 = cell.add_paragraph()
        run(p3, note, size=8, color=MUTED)
        spacing(p3, 2, 0, 1.15)
    spacing(doc.add_paragraph(), 0, 2, 1.0)


def callout(doc, lab, text):
    """Takeaway box: pale ground, orange left edge."""
    t = doc.add_table(rows=1, cols=1)
    cell_pad(t, 110, 190)
    cell = t.rows[0].cells[0]
    shade(cell, CHIP)
    cell_borders(cell, left=(ORANGE, 24))
    p = cell.paragraphs[0]
    run(p, lab.upper(), face=HEAD, size=6.5, bold=True, color=RUST)
    spacing(p, 0, 3, 1.0)
    p2 = cell.add_paragraph()
    run(p2, text, size=10.5)
    spacing(p2, 0, 0, 1.3)
    spacing(doc.add_paragraph(), 0, 4, 1.0)


def quote(doc, text, who):
    q = doc.add_paragraph()
    q.paragraph_format.left_indent = Cm(0.5)
    pborder(q, 'left', ORANGE, 12, space=10)
    run(q, text, size=11.5, italic=True)
    spacing(q, 8, 2, 1.35)
    w = doc.add_paragraph()
    w.paragraph_format.left_indent = Cm(0.5)
    run(w, who, size=8.5, color=MUTED)
    spacing(w, 0, 12, 1.0)


def caption(doc, head, rest, before=4, after=12):
    c = doc.add_paragraph(style='Caption')
    run(c, head + '  ', face=HEAD, size=7.5, bold=True)
    run(c, rest, size=8.5, color=MUTED)
    return spacing(c, before, after, 1.25)


def table(doc, head, rest, header, rows, widths=None, numeric_from=1, summary_last=False, source=None):
    """Ink rule above and below the header, hairline rows, optional summary row; numbers right-aligned."""
    caption(doc, head, rest, 6, 4)
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell_pad(t, 50, 80)
    for i, row in enumerate([header] + rows):
        last = summary_last and i == len(rows)
        for j, val in enumerate(row):
            cell = t.rows[i].cells[j]
            if widths:
                cell.width = Cm(widths[j])
            p = cell.paragraphs[0]
            spacing(p, 0, 0, 1.15)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j >= numeric_from else WD_ALIGN_PARAGRAPH.LEFT
            if i == 0:
                cell_borders(cell, top=(INK, 12), bottom=(INK, 6))
                run(p, str(val), face=HEAD, size=7.5, bold=True)
            else:
                cell_borders(cell, top=(INK, 6)) if last else cell_borders(cell, bottom=(LINE, 4))
                if last:
                    shade(cell, CHIP)
                run(p, str(val), size=9, bold=last)
    if source:
        s = doc.add_paragraph()
        run(s, source, size=7.5, color=MUTED)
        spacing(s, 4, 12, 1.15)


def figure(doc, image, head, rest, width_cm=TEXT_W):
    p = doc.add_paragraph()
    p.add_run().add_picture(str(image), width=Cm(width_cm))
    spacing(p, 4, 0, 1.0)
    caption(doc, head, rest)


# ---------------------------------------------------------------- sample document (no real numbers)

def sample():
    doc = new_doc()
    header_footer(doc, 'adidas · PUMA · On', 'Equity valuation')
    cover(doc, 'Equity valuation · Sportswear', 'Month 2026', ['Valuing', 'the race*'],
          'A business analysis and valuation of adidas AG, PUMA SE and On Holding AG',
          [('Course', 'Business Analysis & Valuation'), ('Group', 'Group name'),
           ('Valuation date', 'Day Month 2026'), ('Authors', 'Names')])

    h1(doc, 1, 'Executive summary', new_page=True)
    body(doc, 'Open with the recommendation and the value range. Follow with the two or three reasons that drive '
              'the result, each in one sentence. A reader who stops after this page should know the answer.')
    kpis(doc, [('€ —', 'Equity value', 'DCF, base case'), ('— %', 'WACC', 'Section 6'),
               ('— %', 'Upside to price', 'Close on valuation date')])
    callout(doc, 'Key takeaway', 'One sentence the reader should remember from this section.')

    h1(doc, 2, 'Industry and strategy')
    h2(doc, 'Competitive position')
    body(doc, 'Subsections use a plain bold heading. Keep paragraphs short and lead with the point, then the '
              'evidence and its source.')
    label(doc, 'Note')
    body(doc, 'A small orange label introduces a short run of related paragraphs.')
    bullets(doc, ['One idea per bullet', 'Parallel wording across bullets', 'No more than five in a list'])
    quote(doc, 'Use a quotation only when the exact words matter, such as management guidance.',
          'Name, role, source, year')

    h1(doc, 3, 'Financial analysis')
    fig = ROOT / 'deliverables' / 'report' / 'figures' / 'fig01_indexed_revenue.png'
    if fig.exists():
        figure(doc, fig, 'Figure 1', 'What the chart shows, in one line. Source: group model.')
    table(doc, 'Table 1', 'Peer snapshot. Caption sits above the table, source below.',
          ['Company', 'Revenue FY25', 'EBIT margin', 'ROIC', 'EV/EBITDA'],
          [['adidas AG', '—', '—', '—', '—'], ['PUMA SE', '—', '—', '—', '—'],
           ['On Holding AG', '—', '—', '—', '—'], ['Peer median', '—', '—', '—', '—']],
          widths=[5.2, 3, 2.8, 2.6, 2.8], summary_last=True,
          source='Source: company annual reports; market data as of the valuation date.')

    h1(doc, 4, 'References')
    ref = body(doc, 'Author, A. (Year). Title of the work. Publisher. https://doi.org/xx — APA 7, hanging indent.')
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
