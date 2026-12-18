# -*- coding: utf-8 -*-
"""One-off idempotente (18-dic-2026) para casasdigital.es:
  - Algeciras en el footer (lista SEO) de todas las páginas
  - Tarjeta de Algeciras y descripciones propias de diseño web Puerto Real / El Puerto en servicios.html
  - Descripciones propias de las tarjetas de diseño web Puerto Real / El Puerto en la home
  - Enlace contextual al diseño web en Puerto Real desde el post del blog
  - Corrección de texto en seo-jerez.html
  - lastmod del sitemap por URL exacta
Se puede reejecutar sin duplicar nada. Uso:
  python3 tools/boost_dw_towns.py                                   -> ediciones HTML
  python3 tools/boost_dw_towns.py --lastmod 2026-12-18 a.html blog/b.html
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
TODAY = "2026-12-18"
NEW_LINK = '<a href="{pre}seo-algeciras.html">SEO Algeciras</a>'
FOOT_RE = re.compile(r'(?P<ind>[ \t]*)<a href="(?P<pre>(?:\.\./)?)seo-puerto-santa-maria\.html">SEO El Puerto de Santa María</a>')
HAS_LINK_RE = re.compile(r'<a href="(?:\.\./)?seo-algeciras\.html">SEO Algeciras</a>')


def rep(h, old, new, label):
    """Idempotente: si `new` ya está, no toca. Si no, exige exactamente 1 coincidencia de `old`."""
    if new in h:
        return h
    n = h.count(old)
    assert n == 1, "%s: esperado 1, hay %d" % (label, n)
    return h.replace(old, new)


def footer(h):
    m = re.search(r"<footer.*?</footer>", h, re.S)
    assert m, "sin bloque <footer>"
    f = m.group(0)
    if HAS_LINK_RE.search(f):
        return h
    ms = list(FOOT_RE.finditer(f))
    assert len(ms) == 1, "footer: %d coincidencias" % len(ms)
    a = ms[0]
    nf = f[:a.end()] + "\n" + a.group("ind") + NEW_LINK.format(pre=a.group("pre")) + f[a.end():]
    return h[:m.start()] + nf + h[m.end():]


def servicios(h):
    h = rep(h,
            '<a href="seo-bahia-cadiz.html">Agencia SEO en la Bahía de Cádiz</a></h3><p>Visión conjunta de los seis municipios y cómo ataco cada zona.</p></div>',
            '<a href="seo-bahia-cadiz.html">Agencia SEO en la Bahía de Cádiz</a></h3><p>Visión conjunta de los seis municipios y cómo ataco cada zona.</p></div>\n'
            '    <div class="service"><div class="service__icon">⚓</div><h3><a href="seo-algeciras.html">Agencia SEO en Algeciras</a></h3>'
            '<p>La ciudad más grande del Campo de Gibraltar: economía diversa y más de 120.000 habitantes.</p></div>',
            "servicios tarjeta algeciras")
    h = rep(h, '<a href="diseno-web-puerto-real.html">Diseño web Puerto Real</a></h3><p>Webs en Puerto Real y la Bahía.</p>',
            '<a href="diseno-web-puerto-real.html">Diseño web Puerto Real</a></h3><p>Casco, Río San Pedro y campus: la búsqueda local con menos competencia.</p>',
            "servicios tarjeta dw Puerto Real")
    h = rep(h, '<a href="diseno-web-puerto-santa-maria.html">Diseño web El Puerto de Santa María</a></h3><p>Webs en El Puerto.</p>',
            '<a href="diseno-web-puerto-santa-maria.html">Diseño web El Puerto de Santa María</a></h3><p>Casco, Valdelagrana y bodegas: todo el año y en temporada.</p>',
            "servicios tarjeta dw El Puerto")
    return h


def home(h):
    h = rep(h, '<a href="diseno-web-puerto-real.html">Diseño web Puerto Real</a></h3><p>Webs que posicionan desde 300 €.</p>',
            '<a href="diseno-web-puerto-real.html">Diseño web Puerto Real</a></h3><p>El municipio donde antes se nota el SEO local. Webs desde 300 €.</p>',
            "home tarjeta dw Puerto Real")
    h = rep(h, '<a href="diseno-web-puerto-santa-maria.html">Diseño web El Puerto de Santa María</a></h3><p>Webs que posicionan desde 300 €.</p>',
            '<a href="diseno-web-puerto-santa-maria.html">Diseño web El Puerto de Santa María</a></h3><p>Casco, Valdelagrana y bodegas. Webs desde 300 €.</p>',
            "home tarjeta dw El Puerto")
    return h


def blog_pr(h):
    h = rep(h, 'con un contrato mínimo de 3 meses, y diseño web desde 300 €.',
            'con un contrato mínimo de 3 meses, y <a href="../diseno-web-puerto-real.html">diseño web en Puerto Real</a> desde 300 €.',
            "blog enlace dw Puerto Real")
    return re.sub(r'("dateModified":\s*")[^"]*(")', lambda m: m.group(1) + TODAY + m.group(2), h, count=1)


def apply():
    files = sorted(f for f in os.listdir(".") if f.endswith(".html"))
    files += sorted("blog/" + f for f in os.listdir("blog") if f.endswith(".html"))
    changed = []
    for f in files:
        h = open(f, encoding="utf-8").read()
        h2 = footer(h)
        if f == "servicios.html":
            h2 = servicios(h2)
        if f == "index.html":
            h2 = home(h2)
        if f == "blog/seo-puerto-real-cadiz.html":
            h2 = blog_pr(h2)
        if f == "seo-jerez.html":
            h2 = rep(h2, "se venden pornetwork y por Kit Digital", "se venden por el Kit Digital", "seo-jerez texto")
        if h2 != h:
            open(f, "w", encoding="utf-8").write(h2)
            changed.append(f)
    print("cambiados (%d): %s" % (len(changed), ", ".join(changed)))


def lastmod(day, paths):
    s = open("sitemap.xml", encoding="utf-8").read()
    for pth in paths:
        loc = "https://casasdigital.es/" + pth
        pat = re.compile(r"(<loc>" + re.escape(loc) + r"</loc>\s*<lastmod>)[^<]*(</lastmod>)")
        n = len(pat.findall(s))
        assert n == 1, "lastmod %s: %d coincidencias" % (loc, n)
        s = pat.sub(lambda m: m.group(1) + day + m.group(2), s)
    open("sitemap.xml", "w", encoding="utf-8").write(s)
    print("lastmod -> %s en %d URLs" % (day, len(paths)))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--lastmod":
        lastmod(sys.argv[2], sys.argv[3:])
    else:
        apply()
