#!/usr/bin/env python3
"""Build one page per project (work/<slug>/index.html) and sitemap.xml from index.html.

Run after editing a project's case file in index.html:
    python3 scripts/build_pages.py
"""
import os, re, json, html, datetime
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://rajucs.github.io/portfolio/"
src = open(os.path.join(ROOT, "index.html"), encoding="utf-8").read()
style = re.search(r"<style>(.*?)</style>", src, re.S).group(1).replace("url(assets/", "url(../../assets/")
articles = re.findall(r'(<article class="project" id="([\w-]+)".*?</article>)', src, re.S)
names = {slug: re.sub(r"<.*?>", "", re.search(r"<h3[^>]*>(.*?)</h3>", a).group(1)) for a, slug in articles}

def text(fragment):
    return html.unescape(re.sub(r"\s+", " ", re.sub(r"<.*?>", " ", fragment))).strip()

def page(article, slug):
    name = names[slug]
    summary = text(re.search(r'<p class="summary">(.*?)</p>', article, re.S).group(1))
    kind = text(re.search(r'<p class="p-kind">(.*?)</p>', article, re.S).group(1))
    body = re.sub(r'(src|href)="(assets/|cv/)', r'\1="../../\2', article)
    body = body.replace('loading="lazy"', 'loading="eager"').replace(f'id="{slug}"', f'id="case-{slug}"', 1)
    url = f"{BASE}work/{slug}/"
    others = "".join(f'<li><a href="../{o}/">{html.escape(names[o])}</a></li>' for _, o in articles if o != slug)
    ld = {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Portfolio", "item": BASE},
            {"@type": "ListItem", "position": 2, "name": "Work", "item": BASE + "#work"},
            {"@type": "ListItem", "position": 3, "name": name, "item": url}]},
        {"@type": "CreativeWork", "name": name, "description": summary, "url": url,
         "creator": {"@type": "Person", "name": "MD. Arman Hossain", "url": BASE}}]}
    title = f"{name}: {kind} case study | MD. Arman Hossain"
    return f'''<!doctype html>
<html lang="en" data-theme="light">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(summary)}">
<link rel="canonical" href="{url}">
<link rel="icon" href="../../favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="../../apple-touch-icon.png">
<meta property="og:type" content="article">
<meta property="og:title" content="{html.escape(name)}, a case study by MD. Arman Hossain">
<meta property="og:description" content="{html.escape(summary)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{BASE}assets/og-image.jpg">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<script>try{{var t=localStorage.getItem('ah-theme');if(t)document.documentElement.dataset.theme=t}}catch(e){{}}</script>
<style>{style}
.case-page{{padding:120px 0 80px}}
.crumbs{{font:500 13px var(--mono);color:var(--muted);margin-bottom:28px}}
.crumbs a{{color:var(--blue)}}
.case-page .project{{border-top:0;padding-top:0}}
.more{{margin-top:56px;padding-top:28px;border-top:1px solid var(--line)}}
.more h2{{font:650 22px var(--display)}}
.more ul{{display:flex;flex-wrap:wrap;gap:10px;list-style:none;padding:0;margin-top:14px}}
.more a{{display:inline-block;padding:9px 14px;border:1px solid var(--line);border-radius:99px;background:var(--surface);color:var(--ink);text-decoration:none}}
.more a:hover{{border-color:var(--blue)}}
.page-cta{{margin-top:48px;padding:28px;border-radius:18px;background:#0e1b2b;color:#e8eef6;display:flex;flex-wrap:wrap;gap:16px;align-items:center;justify-content:space-between}}
.page-cta p{{font:650 22px/1.25 var(--display)}}
.page-cta .btn{{color:#e8eef6;background:transparent;border-color:rgba(255,255,255,.3)}}
.page-cta .btn.solid{{background:#2453ff;border-color:#2453ff;color:#fff}}
</style>
</head>
<body>
<header class="site-header" style="position:fixed"><div class="wrap bar">
  <a class="brand" href="../../" aria-label="MD. Arman Hossain, home"><svg class="mono-mark" viewBox="0 0 40 40" aria-hidden="true"><rect x="1" y="1" width="38" height="38" rx="9"/><path d="M9 29 L15 11 L21 29 M11.5 23 H18.5 M25 11 V29 M33 11 V29 M25 20 H33"/></svg><span class="brand-text"><strong>MD. Arman Hossain</strong><span>Full-stack software engineer</span></span></a>
  <a class="btn solid" href="mailto:arman.cs.bd@gmail.com" style="margin-left:auto">Email me</a>
</div></header>
<main class="case-page"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="../../">Portfolio</a> / <a href="../../#work">Work</a> / {html.escape(name)}</nav>
  {body}
  <div class="page-cta"><p>Need someone to build or take over a project like this?</p><span class="hire-cta" style="margin:0"><a class="btn solid" href="mailto:arman.cs.bd@gmail.com?subject=About%20{html.escape(name)}">Email me</a><a class="btn" href="../../cv/MD_Arman_Hossain_CV.pdf" download>Download CV</a></span></div>
  <section class="more"><h2>More work</h2><ul>{others}</ul></section>
</div></main>
</body>
</html>
'''

os.makedirs(os.path.join(ROOT, "work"), exist_ok=True)
urls = [BASE]
for article, slug in articles:
    d = os.path.join(ROOT, "work", slug); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(article, slug))
    urls.append(f"{BASE}work/{slug}/")
today = datetime.date.today().isoformat()
open(os.path.join(ROOT, "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    + "".join(f"  <url><loc>{u}</loc><lastmod>{today}</lastmod></url>\n" for u in urls) + "</urlset>\n")
# robots.txt only works at the domain root (rajucs.github.io), so it is not written here.
print(f"Built {len(articles)} project pages and sitemap.xml")
