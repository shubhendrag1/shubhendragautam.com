#!/usr/bin/env python3
"""Build the article pages, Writing list, RSS feed, sitemap entries and
home-page "Latest writing" block from articles/*.html.

Run from the site folder after build.py (build.py does not know about
articles):  python3 add_articles.py
To add an article: write articles/<slug>.html and add a row to ARTICLES.
"""
import html
import os
import re
from email.utils import format_datetime
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PUB = ROOT / "public"
SITE = "https://shubhendragautam.com"
BY = " By Shubhendra Gautam, Founder & CEO of TRADO."
TEMPLATE = "backtest-before-you-automate"

# slug, page title, schema headline, meta description (BY is appended), list blurb, date
ARTICLES = [
    ("overfitting-when-a-strategy-memorises-the-past",
     "Overfitting: when a strategy memorises the past",
     "Overfitting: when a trading strategy memorises the past",
     "How overfitting happens in backtests, the warning signs, and five ways to defend a trading strategy against it.",
     "How to tell a strategy that learned from one that memorised.", "2026-12-22"),
    ("risk-limits-before-first-automated-trade",
     "Five risk limits to set before your first automated trade",
     "Five risk limits to set before your first automated trade",
     "Risk per trade, stops, a daily loss limit, an exposure cap and a kill switch: the limits to set before an algo places its first live order.",
     "The limits to decide and write down before an algo goes live.", "2026-12-22"),
    ("paper-trading-before-real-money",
     "Paper trading: the step between a backtest and real money",
     "Paper trading: the step between a backtest and real money",
     "What paper trading shows that a backtest cannot, what it still gets wrong, and how to run a paper test properly before going live.",
     "What paper trading shows that a backtest cannot, and how to run one properly.", "2026-12-22"),
    ("what-no-code-algo-trading-means",
     "What no-code algo trading actually means",
     "What no-code algo trading actually means, and what stays your job",
     "No-code algo trading removes the programming, not the thinking. What these platforms do, what stays your job, and three questions to ask any of them.",
     "No-code removes the programming, not the thinking. What stays your job.", "2026-12-21"),
    ("costs-that-decide-a-crypto-futures-strategy",
     "The costs that decide a crypto futures strategy",
     "The costs that decide a crypto futures strategy: fees, slippage and funding",
     "Fees, slippage and funding are small on one trade and decisive over a thousand. How each works in crypto futures and how to count them.",
     "Fees, slippage and funding: small on one trade, decisive over a thousand.", "2026-12-21"),
    (TEMPLATE,
     "Backtest before you automate",
     "Backtest before you automate: what a backtest can and cannot tell you",
     "What a backtest can and cannot tell you, and how to test a trading strategy without fooling yourself before you automate it.",
     "What a backtest can and cannot tell you, and how to test a strategy without fooling yourself.", "2026-12-20"),
]

FEED_LINK = f'<link rel="alternate" type="application/rss+xml" title="Shubhendra Gautam: Writing" href="{SITE}/feed.xml">'


def esc(s):
    return html.escape(s, quote=False)


def build_pages():
    t_slug, t_title, t_head, t_desc, _, t_date = ARTICLES[-1]
    body = (ROOT / "articles" / f"{t_slug}.html").read_text().strip()
    built = PUB / "writing" / t_slug / "index.html"
    saved = ROOT / "articles" / "_shell.html"  # page frame, kept so a rebuild cannot lose it
    if built.exists() and body in built.read_text():
        shell = built.read_text().replace(body, "@@BODY@@")
        saved.write_text(shell)
    else:
        shell = saved.read_text()
        built.parent.mkdir(parents=True, exist_ok=True)
        built.write_text(shell.replace("@@BODY@@", body))
    t_full = t_desc + BY
    for slug, title, head, desc, _, date in ARTICLES[:-1]:
        full = desc + BY
        s = (shell.replace(t_head, head)
                  .replace(esc(t_full), esc(full)).replace(t_full, full)
                  .replace(t_title, title).replace(t_slug, slug)
                  .replace(f'{t_date}"', f'{date}"'))
        s = s.replace("@@BODY@@", (ROOT / "articles" / f"{slug}.html").read_text().strip())
        out = PUB / "writing" / slug
        out.mkdir(parents=True, exist_ok=True)
        (out / "index.html").write_text(s)


def li(slug, title, blurb):
    return (f'    <li class="panel"><a href="/writing/{slug}/"><strong>{esc(title)}</strong></a>'
            f'<span>{esc(blurb)}</span></li>\n')


def update_writing_index():
    p = PUB / "writing" / "index.html"
    s = p.read_text()
    s = re.sub(r'    <li class="panel"><a href="/writing/[a-z0-9-]+/">.*?</li>\n', "", s)
    anchor = '    <li class="panel"><a href="/journey/">'
    assert anchor in s
    s = s.replace(anchor, "".join(li(a[0], a[1], a[4]) for a in ARTICLES) + anchor)
    p.write_text(s)


def update_sitemap():
    p = PUB / "sitemap.xml"
    s = p.read_text()
    m = re.search(r"[ \t]*<url>\s*<loc>" + re.escape(f"{SITE}/writing/{TEMPLATE}/") + r"</loc>.*?</url>\n?", s, re.S)
    assert m
    block = m.group(0)
    for slug, *_rest in ARTICLES[:-1]:
        if f"/writing/{slug}/" not in s:
            s = s.replace(block, block + block.replace(TEMPLATE, slug))
    p.write_text(s)


def write_feed():
    items = []
    for slug, title, _, desc, _, date in ARTICLES:
        d = datetime.strptime(date, "%Y-%m-%d").replace(hour=4, tzinfo=timezone.utc)
        url = f"{SITE}/writing/{slug}/"
        items.append(f"  <item>\n   <title>{esc(title)}</title>\n   <link>{url}</link>\n"
                     f"   <guid isPermaLink=\"true\">{url}</guid>\n   <pubDate>{format_datetime(d)}</pubDate>\n"
                     f"   <description>{esc(desc)}</description>\n  </item>")
    feed = ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">\n <channel>\n'
            '  <title>Shubhendra Gautam: Writing</title>\n'
            f'  <link>{SITE}/writing/</link>\n'
            f'  <atom:link href="{SITE}/feed.xml" rel="self" type="application/rss+xml"/>\n'
            '  <description>Notes on trading systems, crypto markets in India and building a company, by Shubhendra Gautam, Founder &amp; CEO of TRADO.</description>\n'
            '  <language>en</language>\n' + "\n".join(items) + "\n </channel>\n</rss>\n")
    (PUB / "feed.xml").write_text(feed)


def add_feed_link():
    pages = [PUB / "index.html", PUB / "writing" / "index.html"]
    pages += [PUB / "writing" / a[0] / "index.html" for a in ARTICLES]
    for p in pages:
        s = p.read_text()
        if "application/rss+xml" not in s:
            s = re.sub(r'(<link rel="canonical"[^>]*>\n)', r"\1" + FEED_LINK + "\n", s, count=1)
            p.write_text(s)


def update_home():
    p = PUB / "index.html"
    s = p.read_text()
    s = re.sub(r"<!-- latest-writing -->.*?<!-- /latest-writing -->\n\n", "", s, flags=re.S)
    block = ('<!-- latest-writing -->\n<section class="block">\n'
             '  <div class="head"><div><p class="eyebrow">Writing</p><h2>Latest notes</h2></div>'
             '<p>Short, practical notes on testing and automating trading strategies. <a href="/writing/">All writing &rarr;</a></p></div>\n'
             '  <ul class="posts">\n' + "".join(li(a[0], a[1], a[4]) for a in ARTICLES[:3]) +
             '  </ul>\n</section>\n<!-- /latest-writing -->\n\n')
    anchor = '<section class="cta panel">'
    assert anchor in s
    s = s.replace(anchor, block + anchor, 1)
    p.write_text(s)


if __name__ == "__main__":
    os.chdir(ROOT)
    build_pages()
    update_writing_index()
    update_sitemap()
    write_feed()
    add_feed_link()
    update_home()
    print("articles:", len(ARTICLES))
