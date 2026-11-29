# -*- coding: utf-8 -*-
"""Genera los 5 posts del blog desde sus datos y actualiza blog/index.html. Ejecutar desde la raíz del repo:
   python3 -m tools.build_blog_posts"""
import importlib, os, sys, re
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from tools.blog_post_render import write_post
import html as H

MODULES = ["post_gbp_errores", "post_seo_jerez", "post_local_vs_nacional", "post_auditoria", "post_cuanto_tarda", "post_seo_chiclana", "post_seo_san_fernando", "post_seo_puerto_real"]
BLOG = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "blog")


def main():
    posts = [importlib.import_module("tools." + m).POST for m in MODULES]
    for p in posts:
        path = write_post(p, BLOG)
        h = open(path, encoding="utf-8").read()
        assert "consultor SEO Cádiz" not in h and "consultor seo cadiz" not in h.lower(), f"kw protegida en {p['slug']}"
        # enlaces internos: deben existir en el repo
        for href in re.findall(r'href="(\.\./[^"#]+\.html)"', h):
            target = os.path.join(BLOG, href)
            assert os.path.exists(target), f"enlace roto {href} en {p['slug']}"
        print(f"OK {p['slug']}: {len(h):,} bytes, {h.count('<h2')} h2")
    # blog index
    idx_path = os.path.join(BLOG, "index.html")
    idx = open(idx_path, encoding="utf-8").read()
    cards = ""
    for p in posts:
        if f'href="{p["slug"]}.html"' in idx:
            continue  # idempotente: no duplicar tarjetas
        cards += (f'<a class="post-card" href="{p["slug"]}.html">\n'
                  f'  <span class="post-card__date">{p["date"]}</span>\n'
                  f'  <h3>{H.escape(p["title"])}</h3>\n'
                  f'  <span class="post-card__more">Leer artículo →</span>\n</a>')
    marker = '<main class="container"><div class="posts">'
    assert marker in idx, "no encontrado marker en blog/index.html"
    idx = idx.replace(marker, marker + cards, 1)
    open(idx_path, "w", encoding="utf-8").write(idx)
    print("blog/index.html actualizado con", len(posts), "posts")
    # sitemap
    sm_path = os.path.join(os.path.dirname(BLOG), "sitemap.xml")
    sm = open(sm_path, encoding="utf-8").read()
    today = posts[0]["date"]
    added = 0
    for p in posts:
        url = f"https://casasdigital.es/blog/{p['slug']}.html"
        if url in sm:
            continue
        entry = (f"  <url>\n    <loc>{url}</loc>\n    <lastmod>{today}</lastmod>\n"
                 f"    <changefreq>monthly</changefreq>\n    <priority>0.7</priority>\n  </url>\n")
        sm = sm.replace("</urlset>", entry + "</urlset>", 1)
        added += 1
    open(sm_path, "w", encoding="utf-8").write(sm)
    print(f"sitemap.xml: {added} URLs nuevas")


if __name__ == "__main__":
    main()
