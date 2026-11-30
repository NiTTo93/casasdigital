#!/usr/bin/env python3
"""Añade byline de autor + schema author con sameAs a posts del blog hechos a mano
(los que NO pasan por tools.build_blog_posts). Idempotente.
Uso: python3 tools/add_byline_legacy_posts.py [post.html ...]  (sin args = todos los que falten)"""
import re, json, glob, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUTHOR_URL = "https://casasdigital.es/sobre-mi.html"
LINKEDIN = "https://www.linkedin.com/in/juanjesuscasas/"
IMG = "https://casasdigital.es/img/juan1.jpg"

MESES = ["Enero", "Febrero", "Marzo", "Abril", "Mayo", "Junio", "Julio", "Agosto", "Septiembre", "Octubre", "Noviembre", "Diciembre"]


def byline_html(date_iso):
    y, m = int(date_iso[:4]), int(date_iso[5:7])
    label = f"{MESES[m-1]} {y}"
    return (
        '<div class="article-byline" itemscope itemtype="https://schema.org/Person">'
        f'<a href="../sobre-mi.html" class="article-byline__avatar" rel="author" itemprop="url">'
        f'<img src="../img/juan-casas-160.jpg" alt="Juan Casas" width="44" height="44" loading="lazy" itemprop="image"></a>'
        '<div class="article-byline__text">'
        '<a href="../sobre-mi.html" class="article-byline__name" rel="author" itemprop="name">Juan Casas</a>'
        f'<span class="article-byline__meta">Consultor SEO en Cádiz · <time datetime="{date_iso}">{label}</time></span>'
        '</div></div>'
    )


def process(path):
    h = open(path, encoding="utf-8").read()
    changed = []
    # fecha ISO desde el schema Article
    m = re.search(r'"datePublished":\s*"(\d{4}-\d{2}-\d{2})"', h)
    date = m.group(1) if m else "2026-06-20"

    # 1) byline visible antes del intro (si no existe)
    if 'class="article-byline"' not in h:
        assert h.count('<p class="article-hero__intro">') == 1, path
        h = h.replace('<p class="article-hero__intro">', byline_html(date) + '\n  <p class="article-hero__intro">', 1)
        changed.append("byline")

    # 2) schema author → Persona completa con @id/url/image/sameAs
    new_author = ('"author": {"@type": "Person", "@id": "https://casasdigital.es/#juan-casas", "name": "Juan Casas", '
                  f'"url": "{AUTHOR_URL}", "image": "{IMG}", "sameAs": ["{LINKEDIN}"], "jobTitle": "Consultor SEO"}}')
    old_author_re = re.compile(r'"author":\s*\{[^{}]*\}(?=,?\s*"publisher")', re.S)
    if '"sameAs": ["' + LINKEDIN + '"]' not in h.split('"publisher"')[0]:
        h, n = old_author_re.subn(new_author, h, count=1)
        if n: changed.append("schema")

    # 3) nav Sobre mí → página de autor
    if 'href="../index.html#sobre-mi">Sobre mí' in h:
        h = h.replace('href="../index.html#sobre-mi">Sobre mí', 'href="../sobre-mi.html">Sobre mí'); changed.append("nav")

    # 4) footer social
    SOCIAL = '<div class="footer__social"><a href="https://www.linkedin.com/in/juanjesuscasas/" target="_blank" rel="noopener" aria-label="LinkedIn de Juan Casas">LinkedIn</a></div>'
    if 'footer__social' not in h and '  </div>\n</div>\n</footer>' in h:
        h = h.replace('  </div>\n</div>\n</footer>', '  </div>\n  ' + SOCIAL + '\n</div>\n</footer>', 1); changed.append("social")

    # 5) versión CSS (incluye .article-byline)
    h = re.sub(r'\.\./css/style\.css\?v=[0-9a-z]+', '../css/style.css?v=20261130b', h)

    if changed:
        open(path, "w", encoding="utf-8").write(h)
    return changed


if __name__ == "__main__":
    files = sys.argv[1:] or [f for f in sorted(glob.glob(os.path.join(ROOT, "blog", "*.html")))
                             if not f.endswith("index.html")]
    for f in files:
        try:
            print(f"{' + '.join(process(f)) or 'sin cambios':30s} {os.path.basename(f)}")
        except AssertionError:
            print(f"{'ERROR (patrón no encontrado)':30s} {os.path.basename(f)}")
