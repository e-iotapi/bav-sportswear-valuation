"""Save every chart in the chart book as a transparent PNG (2x) for slides.

Renders chart_book.html?export in headless Chrome twice: once to read each chart's box
(--dump-dom), once to screenshot the transparent page; then crops one PNG per chart.
Run after export_chart_data.py:  .venv/bin/python deliverables/charts/export_pngs.py
"""
import json
import re
import subprocess
import tempfile
from pathlib import Path

from PIL import Image

HERE = Path(__file__).resolve().parent
OUT = HERE / 'png'
SCALE, W, H, PAD = 2, 1200, 14000, 8
url = (HERE / 'chart_book.html').as_uri() + '?export'
chrome = ['google-chrome', '--headless=new', '--hide-scrollbars', f'--window-size={W},{H}',
          '--virtual-time-budget=6000', f'--force-device-scale-factor={SCALE}']

dom = subprocess.run(chrome + ['--dump-dom', url], capture_output=True, text=True, check=True).stdout
rects = json.loads(re.search(r'<pre id="rects"[^>]*>(.*?)</pre>', dom, re.S).group(1).replace('&quot;', '"').replace('&amp;', '&'))
with tempfile.TemporaryDirectory() as tmp:
    shot = Path(tmp) / 'page.png'
    subprocess.run(chrome + ['--default-background-color=00000000', f'--screenshot={shot}', url],
                   capture_output=True, check=True)
    page = Image.open(shot).convert('RGBA')
OUT.mkdir(exist_ok=True)
for old in OUT.glob('*.png'):
    old.unlink()
names = {'f13': 'fig04b', 'f12a': 'fig12a', 'f12b': 'fig12b'}
for r in rects:
    box = [round((r['x'] - PAD) * SCALE), round((r['y'] - PAD) * SCALE), round((r['r'] + PAD) * SCALE), round((r['b'] + PAD) * SCALE)]
    name = names[r['id']] if r['id'] in names else 'fig%02d' % int(r['id'][1:])
    path = OUT / f"{name}{'_' + 'abc'[r['k']] if sum(q['id'] == r['id'] for q in rects) > 1 else ''}.png"
    img = page.crop(box)
    l, t, rr, bb = img.getchannel('A').getbbox()  # trim empty transparent margins
    img = img.crop((max(0, l - PAD * SCALE), max(0, t - PAD * SCALE), min(img.width, rr + PAD * SCALE), min(img.height, bb + PAD * SCALE)))
    img.save(path)
    print(path.relative_to(HERE.parents[1]), img.size)
assert page.getpixel((2, 2))[3] == 0, 'page background is not transparent'
