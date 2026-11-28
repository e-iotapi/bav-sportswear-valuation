"""Sportswear graphics drawn as halftone dots: running shoe, football, jersey, stopwatch.

Each shape is drawn as a mask with PIL, blurred, then sampled on a dot grid; the blurred value sets the
dot radius, so edges fade like a halftone print. Generic shapes only, no brand marks.
Writes inline SVG (for the Slides artifact) and transparent 2x PNGs (for PowerPoint) to assets/.
Run: python3 deliverables/slides/template/dot_graphics.py
"""
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFilter

OUT = Path(__file__).resolve().parent / 'assets'
S = 4  # supersampling for the masks


def layer(w, h, draw):
    im = Image.new('L', (w * S, h * S), 0)
    draw(ImageDraw.Draw(im), lambda pts: [(x * S, y * S) for x, y in pts])
    return im


def shoe(w=600, h=300):
    def upper(d, k):
        d.polygon(k([(40, 212), (30, 150), (38, 108), (70, 94), (110, 108), (140, 104), (198, 62), (240, 56), (262, 70),
                     (300, 96), (360, 124), (420, 148), (500, 166), (560, 180), (590, 198), (592, 212), (40, 212)]), fill=255)
        for i in range(5):  # lace gaps
            x = 222 + i * 36
            d.line(k([(x, 76 + i * 16), (x + 30, 100 + i * 16)]), fill=0, width=10 * S)
        d.line(k([(120, 112), (150, 212)]), fill=0, width=8 * S)   # heel overlay seam
        d.line(k([(470, 158), (520, 212)]), fill=0, width=8 * S)   # toe cap seam

    def sole(d, k):
        d.polygon(k([(30, 216), (598, 216), (602, 230), (582, 248), (52, 252), (30, 238)]), fill=255)
    return w, h, [(upper, '#EE4B1F'), (sole, '#16120F')]


def ball(w=320, h=320):
    import math
    cx, cy, r = 160, 160, 140

    def panels(d, k):
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=255)

    def patches(d, k):
        def pent(x, y, rr, rot):
            return k([(x + rr * math.cos(rot + i * 2 * math.pi / 5), y + rr * math.sin(rot + i * 2 * math.pi / 5)) for i in range(5)])
        d.polygon(pent(cx, cy, 46, -math.pi / 2), fill=255)
        for i in range(5):
            a = -math.pi / 2 + i * 2 * math.pi / 5
            d.polygon(pent(cx + 128 * math.cos(a), cy + 128 * math.sin(a), 40, a + math.pi), fill=255)
        mask = Image.new('L', (w * S, h * S), 0)  # clip to the ball
        ImageDraw.Draw(mask).ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=255)
        return mask
    return w, h, [(panels, '#E45AA9'), (patches, '#16120F')]


def jersey(w=360, h=360):
    def body(d, k):
        d.polygon(k([(110, 40), (150, 30), (180, 52), (210, 30), (250, 40), (330, 90), (300, 150), (262, 128),
                     (262, 330), (98, 330), (98, 128), (60, 150), (30, 90)]), fill=255)
        d.polygon(k([(150, 30), (180, 80), (210, 30), (200, 30), (180, 60), (160, 30)]), fill=0)  # V collar

    def trim(d, k):
        d.line(k([(36, 96), (64, 146)]), fill=255, width=10 * S)
        d.line(k([(324, 96), (296, 146)]), fill=255, width=10 * S)
    return w, h, [(body, '#EE4B1F'), (trim, '#16120F')]


def stopwatch(w=300, h=330):
    cx, cy, r = 150, 190, 118

    def face(d, k):
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=255)
        d.ellipse([(cx - r + 22) * S, (cy - r + 22) * S, (cx + r - 22) * S, (cy + r - 22) * S], fill=0)
        d.rectangle(k([(132, 38), (168, 64)]), fill=255)
        d.rectangle(k([(142, 62), (158, 76)]), fill=255)
        d.polygon(k([(228, 86), (250, 64), (264, 78), (242, 100)]), fill=255)

    def hand(d, k):
        d.line(k([(cx, cy), (cx + 58, cy - 64)]), fill=255, width=9 * S)
        d.ellipse([(cx - 12) * S, (cy - 12) * S, (cx + 12) * S, (cy + 12) * S], fill=255)
    return w, h, [(face, '#B8390F'), (hand, '#16120F')]


def dots(spec, step=10, rmax=4.3, blur=3):
    w, h, layers = spec
    circles, taken = [], set()
    for draw, color in reversed(layers):  # top layer first so it wins the grid cell
        holder = {}

        def run(d, k):
            holder['clip'] = draw(d, k)
        m = layer(w, h, run)
        if holder.get('clip') is not None:
            m = Image.composite(m, Image.new('L', m.size, 0), holder['clip'])
        m = m.filter(ImageFilter.GaussianBlur(blur * S)).resize((w, h), Image.LANCZOS)
        px = m.load()
        for gy in range(step // 2, h, step):
            for gx in range(step // 2 + (step // 2 if (gy // step) % 2 else 0), w, step):
                v = px[gx, gy] / 255
                if v > 0.18 and (gx, gy) not in taken:
                    taken.add((gx, gy))
                    circles.append((gx, gy, round(rmax * min(1, v * 1.25), 1), color))
    return w, h, circles


def svg(name, data, label):
    w, h, cs = data
    body = ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x, y, r, c in cs)
    return f'<svg class="dg {name}" aria-label="{label}" width="{w}" height="{h}" viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg">{body}</svg>'


def png(path, data, scale=2):
    w, h, cs = data
    im = Image.new('RGBA', (w * scale * S, h * scale * S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    k = scale * S
    for x, y, r, c in cs:
        d.ellipse([(x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k], fill=c)
    im.resize((w * scale, h * scale), Image.LANCZOS).save(path)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True)
    items = {'shoe': (shoe(), 'Running shoe drawn in halftone dots'),
             'ball': (ball(), 'Football drawn in halftone dots'),
             'jersey': (jersey(), 'Sports jersey drawn in halftone dots'),
             'stopwatch': (stopwatch(), 'Stopwatch drawn in halftone dots')}
    snippets = {}
    for name, (spec, label) in items.items():
        data = dots(spec)
        snippets[name] = svg(name, data, label)
        png(OUT / f'dots_{name}.png', data)
        print(name, len(data[2]), 'dots', len(snippets[name]), 'bytes')
    (OUT / 'dot_graphics.json').write_text(json.dumps(snippets))
