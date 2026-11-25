import re, subprocess, functools
RAW = "/home/eiotapi/Desktop/Acads/BAV/Assignment/data/raw/puma/"
TOK = re.compile(r"[–-]?\d[\d.,]*%?")

@functools.lru_cache(None)
def lines(src, pg):
    t = subprocess.run(["pdftotext", "-layout", "-f", str(pg), "-l", str(pg), RAW + src + ".pdf", "-"],
                       capture_output=True, text=True).stdout
    return tuple(re.sub(r"\s+", " ", l).strip() for l in t.splitlines() if l.strip())

def norm(tok, german=False):
    tok = tok.replace("–", "-").rstrip("%")
    if german:
        tok = tok.replace(".", "").replace(",", ".")
    else:
        tok = tok.replace(",", "")
    return str(float(tok))

def grab(src, pg, label, col, nth=0, german=False):
    """value at token index `col` (neg = from end) on the nth line whose start matches regex `label`."""
    ls = lines(src, pg)
    hits = [i for i, l in enumerate(ls) if re.match(label, l, re.I)]
    if len(hits) <= nth:
        raise LookupError(f"{src} pdf{pg}: no line /{label}/ (#{nth})")
    i = hits[nth]
    l = ls[i]
    m = re.match(label, l, re.I)
    toks = TOK.findall(l[m.end():])
    nxt_numeric = i + 1 < len(ls) and re.match(r"[–-]?\d", ls[i + 1])
    if (len(toks) < (abs(col) if col < 0 else col + 1) or (len(toks) <= 1 and nxt_numeric)) and i + 1 < len(ls):
        l = l + " " + ls[i + 1]  # values wrapped onto next line (footnote marker on label line)
        toks = TOK.findall(l[m.end():])
    try:
        return norm(toks[col], german)
    except IndexError:
        raise LookupError(f"{src} pdf{pg}: /{label}/ line '{l}' has no token {col}")

def verify(src, pg, value):
    """typed value must appear as a number on the page (EN or DE format)."""
    v = float(value)
    for l in lines(src, pg):
        for t in TOK.findall(l):
            for g in (False, True):
                try:
                    if abs(float(norm(t, g)) - v) < 1e-9 or abs(abs(float(norm(t, g))) - abs(v)) < 1e-9:
                        return True
                except ValueError:
                    pass
    raise LookupError(f"{src} pdf{pg}: value {value} not found on page")
