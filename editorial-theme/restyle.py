"""Apply the editorial theme to the built pages in public/. Safe to run again after any rebuild.

Run from the site folder:  python3 -I restyle.py
"""
import glob
import re
import shutil

VERSION = "2026-12-24a"
FONTS = ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?'
         'family=Instrument+Sans:wght@400;500;600&amp;family=Newsreader:opsz,wght@6..72,400;6..72,500&amp;display=swap">')

# Labels that only repeated the heading under them: removed.
DROP = {"404", "About", "Backed by and featured in", "Backing and recognition", "Contact", "Elsewhere",
        "Every step, dated", "Founding team", "Now building", "Photos", "Press and media", "Products",
        "The journey", "The short version", "Writing"}

EYEBROW = re.compile(r'[ \t]*<p class="eyebrow">(.*?)</p>\s*(<h[12][^>]*>.*?</h[12]>)', re.S)


def eyebrow(m):
    label, heading = m.group(1).strip(), m.group(2)
    if label in DROP:
        return heading
    label = re.sub(r"^Writing\s*&middot;\s*", "", label)          # article pages keep only the date
    label = label.replace("&nbsp;/&nbsp;", "&middot;")
    return f'{heading}\n<p class="meta">{label}</p>'


def restyle(s):
    s = re.sub(r'<link rel="stylesheet" href="https://fonts\.googleapis\.com/css2\?[^"]*">', FONTS, s)
    s = re.sub(r'/style\.css\?v=[^"]*', f"/style.css?v={VERSION}", s)
    s = EYEBROW.sub(eyebrow, s)
    s = s.replace('<h1><span>Shubhendra</span><span class="grad">Gautam</span></h1>', '<h1>Shubhendra <span>Gautam</span></h1>')
    s = re.sub(r'<span class="grad">(.*?)</span>', r"\1", s)
    s = re.sub(r'<span class="mark" aria-hidden="true">SG</span>', "", s)
    s = re.sub(r'\s*<figcaption class="chip">.*?</figcaption>', "", s, flags=re.S)
    s = re.sub(r'\s*<div class="bar">.*?</div>', "", s, flags=re.S)
    s = re.sub(r'<li>(<time>[^<]*</time>)<b class="t-fail">[^<]*</b>', r'<li class="fail">\1', s)
    s = re.sub(r'<b class="t-[a-z]+">[^<]*</b>', "", s)
    s = re.sub(r'<span class="num">\d\d / (\d{4}) - ([^<]+)</span>', r'<span class="num">\1 to \2</span>', s)
    return s


n = 0
for f in glob.glob("public/**/*.html", recursive=True):
    old = open(f, encoding="utf-8").read()
    new = restyle(old)
    if new != old:
        open(f, "w", encoding="utf-8").write(new)
        n += 1
shutil.copyfile("theme.css", "public/style.css")
print("pages changed:", n)
