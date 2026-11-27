#!/usr/bin/env python3
"""Word document template in the "Valuing the race" slide style (adidas · PUMA · On).

Writes, next to this script:
  BAV_Doc_Template.docx  sample document showing every style, with placeholder text
  BAV_Doc_Template.dotx  the same file as a Word template (File > New from it)
  dots.png               the halftone corner used on the cover

Look: white page, ink text, one orange accent; the halftone dots appear only on the
cover. Fonts are Arial (on every machine, close to the deck's Inter Tight); change
FONT to 'Inter Tight' if every reader has it installed.

The helpers (h1, kpis, table, figure, callout) are importable so a build script can
write a real document in this style:  from make_doc_template import new_doc, h1, ...
Run: .venv/bin/python deliverables/docs/make_doc_template.py
"""
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FONT = 'Arial'
INK, ORANGE, RUST, MUTED = '16120F', 'EE4B1F', 'B8390F', '5E554E'
LINE, CHIP, PAPER = 'E4DED7', 'F2EEEA', 'FAF8F5'


def rgb(h):
    return RGBColor.from_string(h)


# ---------------------------------------------------------------- low-level XML helpers

def _border(el_pr, tag, side, color, size, space=4):
    box = el_pr.find(qn(tag))
    if box is None:
        box = OxmlElement(tag)
        el_pr.append(box)
    b = OxmlElement(f'w:{side}')
    b.set(qn('w:val'), 'single')
    b.set(qn('w:sz'), str(size))  # eighths of a point
    b.set(qn('w:space'), str(space))
    b.set(qn('w:color'), color)
    box.append(b)


def shade(cell, hexcolor):
    tcpr = cell._tc.get_or_add_tcPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:color'), 'auto')
    sh.set(qn('w:fill'), hexcolor)
    tcpr.append(sh)


def cell_borders(cell, **sides):  # sides: top/bottom/left/right = (color, size) or None for none
    tcpr = cell._tc.get_or_add_tcPr()
    box = OxmlElement('w:tcBorders')
    for side in ('top', 'left', 'bottom', 'right'):
        b = OxmlElement(f'w:{side}')
        spec = sides.get(side)
        if spec:
            b.set(qn('w:val'), 'single')
            b.set(qn('w:sz'), str(spec[1]))
            b.set(qn('w:color'), spec[0])
        else:
            b.set(qn('w:val'), 'nil')
        box.append(b)
    tcpr.append(box)


def page_field(run):
    for kind, text in (('begin', None), (None, 'PAGE'), ('end', None)):
        if kind:
            f = OxmlElement('w:fldChar')
            f.set(qn('w:fldCharType'), kind)
            run._r.append(f)
        else:
            t = OxmlElement('w:instrText')
            t.set(qn('xml:space'), 'preserve')
            t.text = text
            run._r.append(t)


def font(style_or_run, size=None, bold=None, italic=None, color=INK, caps=None, spacing=None):
    f = style_or_run.font
    f.name = FONT
    if size:
        f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    if color:
        f.color.rgb = rgb(color)
    if caps is not None:
        f.all_caps = caps
    el = style_or_run.element
    rpr = el.get_or_add_rPr()
    rf = rpr.find(qn('w:rFonts'))
    if rf is None:
        rf = OxmlElement('w:rFonts')
        rpr.append(rf)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rf.set(qn(a), FONT)
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        rf.attrib.pop(qn(a), None)
    if spacing is not None:  # letter-spacing in twentieths of a point
        sp = OxmlElement('w:spacing')
        sp.set(qn('w:val'), str(spacing))
        rpr.append(sp)


# ---------------------------------------------------------------- document and styles

def dots_png(path):
    """Halftone corner: three quarter-discs of dots (pink small, orange larger), like the slides."""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig = plt.figure(figsize=(3.6, 3.6), dpi=200)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 360)
    ax.set_ylim(360, 0)
    ax.axis('off')
    for x in range(10, 360, 20):
        for y in range(10, 360, 20):
            d = ((360 - x) ** 2 + y ** 2) ** 0.5
            if d < 130:
                ax.add_patch(plt.Circle((x, y), 8.5, color='#' + ORANGE, lw=0))
            elif d < 230:
                ax.add_patch(plt.Circle((x, y), 5, color='#' + ORANGE, lw=0))
            elif d < 340:
                ax.add_patch(plt.Circle((x, y), 2.2, color='#E45AA9', lw=0))
    fig.savefig(path, transparent=True)
    plt.close(fig)


def new_doc():
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    for side in ('left_margin', 'right_margin'):
        setattr(sec, side, Cm(2.3))
    sec.top_margin, sec.bottom_margin = Cm(2.4), Cm(2.2)
    sec.header_distance = sec.footer_distance = Cm(1.1)
    st = doc.styles

    n = st['Normal']
    font(n, 10.5, color=INK)
    n.paragraph_format.space_after = Pt(8)
    n.paragraph_format.line_spacing = 1.2

    t = st['Title']
    font(t, 34, bold=True)
    t.paragraph_format.space_after = Pt(6)
    t.paragraph_format.line_spacing = 1.0
    for el, tag in ((t.element.get_or_add_pPr(), 'w:pBdr'), (st['Subtitle'].element.get_or_add_rPr(), 'w:spacing')):
        for child in el.findall(qn(tag)):  # drop the default template's title rule and subtitle tracking
            el.remove(child)

    s = st['Subtitle']
    font(s, 14, italic=False, color=MUTED)
    s.paragraph_format.space_after = Pt(18)

    for name, size, before, after in (('Heading 1', 18, 24, 10), ('Heading 2', 13, 16, 6), ('Heading 3', 9, 12, 4)):
        h = st[name]
        font(h, size, bold=True, italic=False, color=RUST if name == 'Heading 3' else INK,
             caps=name == 'Heading 3', spacing=30 if name == 'Heading 3' else None)
        pf = h.paragraph_format
        pf.space_before, pf.space_after = Pt(before), Pt(after)
        pf.keep_with_next = True
        pf.line_spacing = 1.05
    _border(st['Heading 1'].element.get_or_add_pPr(), 'w:pBdr', 'bottom', LINE, 6, 6)

    c = st['Caption']
    font(c, 8.5, bold=False, italic=False, color=MUTED)
    c.paragraph_format.space_before, c.paragraph_format.space_after = Pt(4), Pt(14)

    q = st['Quote']
    font(q, 12, italic=False, color=INK)
    q.paragraph_format.left_indent = Cm(0.6)
    q.paragraph_format.space_before = q.paragraph_format.space_after = Pt(10)
    _border(q.element.get_or_add_pPr(), 'w:pBdr', 'left', ORANGE, 24, 12)

    for name in ('List Bullet', 'List Number'):
        font(st[name], 10.5, color=INK)
        st[name].paragraph_format.space_after = Pt(4)

    src = st.add_style('Source Note', 1)
    src.base_style = n
    font(src, 8, color=MUTED)
    src.paragraph_format.space_after = Pt(12)

    lbl = st.add_style('Label Chip', 1)
    lbl.base_style = n
    font(lbl, 11, color=INK)
    lbl.paragraph_format.space_after = Pt(0)
    return doc


def header_footer(sec, left_text):
    sec.different_first_page_header_footer = True
    hp = sec.header.paragraphs[0]
    hp.text = ''
    r = hp.add_run(left_text)
    font(r, 8, color=MUTED)
    hp.paragraph_format.space_after = Pt(0)
    _border(hp._p.get_or_add_pPr(), 'w:pBdr', 'bottom', LINE, 4, 6)
    fp = sec.footer.paragraphs[0]
    fp.text = ''
    fp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r = fp.add_run()
    font(r, 9, bold=True, color=RUST)
    page_field(r)


# ---------------------------------------------------------------- content helpers

def cover(doc, title_lines, subtitle, chip, meta):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.space_after = Pt(90)
    p.add_run().add_picture(str(HERE / 'dots.png'), width=Cm(4.2))
    for line in title_lines:
        doc.add_paragraph(line, style='Title')
    doc.add_paragraph(subtitle, style='Subtitle')
    cp = doc.add_paragraph(style='Label Chip')
    r = cp.add_run(f'  {chip}  ')
    font(r, 11, color=INK)
    rpr = r._r.get_or_add_rPr()
    sh = OxmlElement('w:shd')
    sh.set(qn('w:val'), 'clear')
    sh.set(qn('w:fill'), CHIP)
    rpr.append(sh)
    gap = doc.add_paragraph()
    gap.paragraph_format.space_after = Pt(260)
    for k, v in meta:
        m = doc.add_paragraph()
        m.paragraph_format.space_after = Pt(2)
        a = m.add_run(f'{k}   ')
        font(a, 8, bold=True, color=RUST, caps=True, spacing=30)
        b = m.add_run(v)
        font(b, 10, color=INK)


def h1(doc, num, text, new_page=False):
    p = doc.add_paragraph(style='Heading 1')
    p.paragraph_format.page_break_before = new_page
    r = p.add_run(f'{num:02d}   ')
    font(r, 18, bold=True, color=ORANGE)
    p.add_run(text)
    return p


def kpis(doc, items):
    """Key-figure row: [(big value, label, note)], echoing the slide's big-number layout."""
    t = doc.add_table(rows=1, cols=len(items))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for cell, (big, label, note) in zip(t.rows[0].cells, items):
        cell_borders(cell, top=(INK, 12))
        p = cell.paragraphs[0]
        p.paragraph_format.space_before = Pt(6)
        p.paragraph_format.space_after = Pt(0)
        font(p.add_run(big), 24, bold=True, color=ORANGE)
        p2 = cell.add_paragraph()
        p2.paragraph_format.space_after = Pt(0)
        font(p2.add_run(label), 9.5, bold=True, color=INK)
        p3 = cell.add_paragraph()
        font(p3.add_run(note), 8, color=MUTED)
    doc.add_paragraph().paragraph_format.space_after = Pt(4)


def table(doc, caption, header, rows, widths=None, numeric_from=1, summary_last=False, source=None):
    """Ink header row, hairline rows, optional shaded summary row; numbers right-aligned."""
    doc.add_paragraph(caption, style='Caption').paragraph_format.space_after = Pt(4)
    t = doc.add_table(rows=1 + len(rows), cols=len(header))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for i, row in enumerate([header] + rows):
        last = summary_last and i == len(rows)
        for j, val in enumerate(row):
            cell = t.rows[i].cells[j]
            if widths:
                cell.width = Cm(widths[j])
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            p.alignment = WD_ALIGN_PARAGRAPH.RIGHT if j >= numeric_from else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(str(val))
            if i == 0:
                shade(cell, INK)
                cell_borders(cell)
                font(r, 9, bold=True, color=PAPER)
            else:
                if last:
                    shade(cell, CHIP)
                cell_borders(cell, bottom=(LINE, 6))
                font(r, 9, bold=last, color=INK)
    if source:
        doc.add_paragraph(source, style='Source Note').paragraph_format.space_before = Pt(4)


def figure(doc, image, caption, width_cm=16.4):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(0)
    p.add_run().add_picture(str(image), width=Cm(width_cm))
    c = doc.add_paragraph(style='Caption')
    head, _, rest = caption.partition('.')
    font(c.add_run(head + '.'), 8.5, bold=True, color=INK)
    font(c.add_run(rest), 8.5, color=MUTED)


def callout(doc, label, text):
    """Shaded key-takeaway box with an orange left rule."""
    t = doc.add_table(rows=1, cols=1)
    cell = t.rows[0].cells[0]
    shade(cell, CHIP)
    cell_borders(cell, left=(ORANGE, 24))
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    font(p.add_run(label), 8, bold=True, color=RUST, caps=True, spacing=30)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(6)
    font(p2.add_run(text), 10.5, color=INK)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


# ---------------------------------------------------------------- sample document (placeholders only)

def sample():
    dots_png(HERE / 'dots.png')
    doc = new_doc()
    header_footer(doc.sections[0], 'adidas · PUMA · On — Equity valuation')
    cover(doc, ['Valuing', 'the race*'], 'Business analysis and equity valuation of three sportswear companies',
          'adidas AG · PUMA SE · On Holding AG',
          [('Course', 'Business Analysis & Valuation'), ('Group', '[Group name and members]'),
           ('Valuation date', '[Date]'), ('Submitted', '[Date]')])

    h1(doc, 1, 'Executive summary', new_page=True)
    doc.add_paragraph('[Two or three short paragraphs. State the recommendation first, then the value range, '
                      'then the two or three reasons that drive it. This is body text: Arial 10.5 pt, 1.2 line '
                      'spacing, ink colour on white.]')
    kpis(doc, [('€XXbn', '[Equity value]', '[DCF base case]'), ('X.X%', '[WACC]', '[CAPM inputs, section 6]'),
               ('+XX%', '[Upside vs price]', '[Close on valuation date]')])
    callout(doc, 'Key takeaway', '[One sentence the reader should remember from this section.]')

    h1(doc, 2, 'Industry and strategy')
    doc.add_paragraph('Section heading', style='Heading 2')
    doc.add_paragraph('[Heading 2 opens a subsection. Heading 3 below is a small orange label for a run of '
                      'related paragraphs.]')
    doc.add_paragraph('Label heading', style='Heading 3')
    doc.add_paragraph('[Body paragraph.]')
    for b in ('[Bulleted point, one idea per line]', '[Second point]', '[Third point]'):
        doc.add_paragraph(b, style='List Bullet')
    doc.add_paragraph('“[A quotation from management or an analyst, set off with an orange rule.]” — [Name, role, source]',
                      style='Quote')

    h1(doc, 3, 'Financial analysis')
    fig = ROOT / 'deliverables' / 'report' / 'figures' / 'fig01_indexed_revenue.png'
    if fig.exists():
        figure(doc, fig, 'Figure 1. [Caption: what the chart shows, then the source.]')
    table(doc, 'Table 1. [Peer snapshot: caption above the table]',
          ['Company', 'Revenue FY25', 'EBIT margin', 'ROIC', 'EV/EBITDA'],
          [['adidas AG', '€XX.Xbn', 'X.X%', 'X.X%', 'X.Xx'], ['PUMA SE', '€X.Xbn', 'X.X%', 'X.X%', 'X.Xx'],
           ['On Holding AG', 'CHF X.Xbn', 'X.X%', 'X.X%', 'X.Xx'], ['Peer median', '—', 'X.X%', 'X.X%', 'X.Xx']],
          widths=[5.2, 3, 2.8, 2.6, 2.8], summary_last=True,
          source='Source: [annual reports, page; market data as of the valuation date]. Placeholder values.')

    h1(doc, 4, 'References')
    ref = doc.add_paragraph('[Author, A. (Year). Title. Publisher. URL — APA 7, hanging indent.]')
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
    assert b'template.main' in zipfile.ZipFile(dotx).read('[Content_Types].xml')
    print(out, dotx, sep='\n')


if __name__ == '__main__':
    sample()
