#!/usr/bin/env python3
"""Monta las landings de sector (seo-notarias / seo-joyerias) desde fragmentos.

Uso: python3 tools/build_sector_page.py <pagina.html> <dir_fragments>
Los fragmentos (prosa) viven en <dir_fragments>/NN_*.html + faq.txt + meta.txt.
Head (nav incluida) y footer se toman de la pagina actual para no tocar el diseno.
"""
import json
import os
import re
import sys
from html.parser import HTMLParser

R = '/root/casasdigital-repo/'
SITE = 'https://casasdigital.es/'
FECHA = '2026-12-16'
VOID = {'meta', 'link', 'br', 'img', 'hr', 'input', 'source', 'path', 'area',
        'base', 'col', 'embed', 'param', 'track', 'wbr'}
CITIES = ['Cádiz', 'Jerez de la Frontera', 'San Fernando', 'Chiclana de la Frontera',
          'Puerto Real', 'El Puerto de Santa María']
WIKI = {
    'Cádiz': 'C%C3%A1diz', 'Jerez de la Frontera': 'Jerez_de_la_Frontera',
    'San Fernando': 'San_Fernando_(Espa%C3%B1a)',
    'Chiclana de la Frontera': 'Chiclana_de_la_Frontera', 'Puerto Real': 'Puerto_Real',
    'El Puerto de Santa María': 'El_Puerto_de_Santa_Mar%C3%ADa'}


def read(p):
    with open(p, encoding='utf-8') as f:
        return f.read()


def kv(d):
    out = {}
    for line in read(os.path.join(d, 'meta.txt')).split('\n'):
        line = line.strip()
        if line:
            k, v = line.split('|||', 1)
            assert k not in out, 'clave duplicada ' + k
            out[k] = v.strip()
    return out


def faqs(d):
    out = []
    for line in read(os.path.join(d, 'faq.txt')).split('\n'):
        if line.strip():
            q, a = line.split('|||', 1)
            out.append((q.strip(), a.strip()))
    return out


def plain(s):
    return re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', s)).strip()


class Balance(HTMLParser):
    def __init__(self):
        super().__init__()
        self.stack = []
        self.err = []

    def handle_starttag(self, tag, attrs):
        if tag not in VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.err.append('%s (esperado %s)' % (tag, self.stack[-1] if self.stack else 'nada'))
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()


def ld(obj):
    return '<script type="application/ld+json">\n' + json.dumps(obj, ensure_ascii=False, indent=2) + '\n</script>\n'


def stack_tables(body):
    """Movil: cada fila de la tabla pasa a ser una tarjeta (CSS .t-stack) y cada celda
    lleva en data-l el nombre de su columna para mostrarlo como etiqueta."""
    def table(m):
        t = m.group(0)
        if 't-stack' in t:
            return t
        heads = [plain(x) for x in re.findall(r'<th scope="col">(.*?)</th>', t)]
        assert heads, 'tabla sin thead'

        def row(rm):
            k = [1] if '<th scope="row">' in rm.group(0) else [0]

            def td(_):
                lab = heads[k[0]]
                k[0] += 1
                assert '"' not in lab
                return '<td data-l="%s">' % lab
            return re.sub(r'<td>', td, rm.group(0))
        n = t.count('<td>')
        t2 = re.sub(r'<tr>.*?</tr>', row, t, flags=re.S)
        assert t2.count('data-l=') == n, 'celdas sin etiqueta'
        return t2.replace('<table class="price-table', '<table class="price-table t-stack', 1)
    return re.sub(r'<table class="price-table[^"]*"[^>]*>.*?</table>', table, body, flags=re.S)


def build(page, d):
    path = R + page
    h = read(path)
    m = kv(d)
    url = SITE + page
    assert h.count('<section class="page-hero"') == 1 and h.count('<footer class="footer">') == 1
    head = h[:h.index('<section class="page-hero"')]
    foot = h[h.index('<footer class="footer">'):]

    # --- head
    assert h.count('<title>') == 1
    head = re.sub(r'<title>.*?</title>', '<title>' + m['title'] + '</title>', head, flags=re.S)
    assert '"' not in m['desc']
    head, n = re.subn(r'<meta name="description" content="[^"]*">',
                      '<meta name="description" content="' + m['desc'] + '">', head)
    assert n == 1
    head, n = re.subn(r'<meta property="article:modified_time" content="[^"]*">',
                      '<meta property="article:modified_time" content="' + FECHA + '">', head)
    assert n == 1
    if 'property="og:title"' not in head:
        og = ('<meta property="og:type" content="website">\n'
              '<meta property="og:locale" content="es_ES">\n'
              '<meta property="og:site_name" content="Casas Digital">\n'
              '<meta property="og:title" content="' + m['title'] + '">\n'
              '<meta property="og:description" content="' + m['desc'] + '">\n'
              '<meta property="og:url" content="' + url + '">\n'
              '<meta name="twitter:card" content="summary">\n')
        head = head.replace('<meta name="robots" content="index,follow">\n', '<meta name="robots" content="index,follow">\n' + og, 1)
    assert 'property="og:title"' in head

    fl = faqs(d)
    faq_schema = {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': plain(a)}} for q, a in fl]}
    extra = ld(faq_schema) + ld({
        '@context': 'https://schema.org',
        '@graph': [
            {'@type': 'WebPage', '@id': url + '#webpage', 'url': url, 'name': m['title'],
             'description': m['desc'], 'inLanguage': 'es', 'dateModified': FECHA,
             'mainEntity': {'@id': url + '#servicio'}},
            {'@type': 'Service', '@id': url + '#servicio', 'name': m['service_name'],
             'serviceType': m['service_type'], 'description': m['service_desc'], 'url': url,
             'provider': {'@id': SITE + '#org'},
             'areaServed': [{'@type': 'City', 'name': c, 'sameAs': 'https://es.wikipedia.org/wiki/' + WIKI[c]} for c in CITIES]}]})

    blocks = list(re.finditer(r'<script type="application/ld\+json">.*?</script>\n', head, flags=re.S))
    assert len(blocks) in (3, 4) and '"FAQPage"' in blocks[0].group(0), len(blocks)
    for b in [x for x in blocks if '"WebPage"' in x.group(0)]:
        head = head[:b.start()] + head[b.end():]
    blocks = list(re.finditer(r'<script type="application/ld\+json">.*?</script>\n', head, flags=re.S))
    assert len(blocks) == 3 and '"ProfessionalService"' in blocks[1].group(0) and '"BreadcrumbList"' in blocks[2].group(0)
    head = head[:blocks[0].start()] + extra + head[blocks[0].end():]
    assert head.count('"@type": "ProfessionalService"') == 1 and head.count('"BreadcrumbList"') == 1

    # --- cuerpo
    hero = ('<section class="page-hero" style="padding-top: 120px;">\n<div class="container">\n'
            '  <div class="breadcrumb"><a href="/">Inicio</a> › <a href="servicios.html">Servicios</a> › ' + m['breadcrumb'] + '</div>\n'
            '  <div class="page-hero__tag">' + m['tag'] + '</div>\n'
            '  <h1>' + m['h1'] + '</h1>\n'
            '  <p class="page-hero__sub">' + m['sub'] + '</p>\n'
            '  <div class="hero__btns">\n'
            '    <a href="contacto.html" class="btn btn--primary">Pide tu auditoría gratis →</a>\n'
            '    <a href="https://wa.me/34610304263" class="btn btn--outline" target="_blank" rel="noopener">💬 Preguntar por WhatsApp</a>\n'
            '  </div>\n</div>\n</section>\n\n')

    parts = sorted(f for f in os.listdir(d) if re.match(r'\d\d_.*\.html$', f))
    secs = [read(os.path.join(d, f)).strip() + '\n\n' for f in parts]
    faqsec = ('<section class="section">\n<div class="container">\n'
              '  <p class="section__tag">Preguntas frecuentes</p>\n'
              '  <h2 class="section__title">' + m['faq_title'] + '</h2>\n'
              '  <p class="section__sub">' + m['faq_sub'] + '</p>\n  <div class="faq">\n' + ''.join(
                  '    <div class="faq__item">\n      <div class="faq__q">' + q + '</div>\n      <div class="faq__a">' + a + '</div>\n    </div>\n'
                  for q, a in fl) + '  </div>\n</div>\n</section>\n\n')
    cut = [i for i, f in enumerate(parts) if f[:2] >= m['faq_before']]
    i = cut[0] if cut else len(secs)
    body = stack_tables(hero + ''.join(secs[:i]) + faqsec + ''.join(secs[i:]))
    out = head + body + foot

    # --- validaciones
    b = Balance()
    b.feed(out)
    assert not b.err and not b.stack, ('balance', b.err[:5], b.stack[:5])
    vis = re.findall(r'<div class="faq__q">(.*?)</div>\s*<div class="faq__a">', out, flags=re.S)
    assert [plain(v) for v in vis] == [q for q, _ in fl], 'FAQ visible != schema'
    assert out.count('<h1') == 1
    hs = re.findall(r'<(h[1-4])', out)
    prev = 1
    for t in hs:
        lv = int(t[1])
        assert lv <= prev + 1, 'salto de heading h%d -> h%d' % (prev, lv)
        prev = lv
    main = out[out.index('<section class="page-hero"'):out.index('<footer class="footer">')]
    kinds = ['dark' if 'section--dark' in k else k for k in re.findall(r'<section class="([^"]*)"', main) if 'page-hero' not in k and k != 'cta']
    for a, c in zip(kinds, kinds[1:]):
        assert a != c, 'dos secciones seguidas del mismo color'
    assert not re.search(r'[\u4e00-\u9fff\u0400-\u04ff\u3040-\u30ff]', out), 'caracteres raros'
    assert 'see continuation' not in out and '{' not in plain(re.sub(r'<script.*?</script>', '', main, flags=re.S))
    nlinks = 0
    for href in set(re.findall(r'href="([^"#?]+)', main)):
        nlinks += 1
        if href.startswith(('http', 'mailto:', 'tel:')) or href == '/':
            continue
        assert os.path.exists(os.path.normpath(os.path.join(R, href))), 'enlace roto ' + href
    for src in set(re.findall(r'<img [^>]*src="([^"]+)"', main)):
        assert os.path.exists(os.path.normpath(os.path.join(R, src))), 'imagen rota ' + src
    text = plain(re.sub(r'<(script|style)[^>]*>.*?</\1>', '', main, flags=re.S))
    words = text.split()
    rep = [w for i, w in enumerate(words[1:]) if w.lower() == words[i].lower() and len(w) > 2]
    with open(path, 'w', encoding='utf-8') as f:
        f.write(out)
    print(page, 'OK | palabras cuerpo:', len(words), '| H2:', hs.count('h2'), 'H3:', hs.count('h3'),
          '| FAQ:', len(fl), '| secciones:', len(kinds), '| enlaces internos:', nlinks,
          '| title:', len(m['title']), 'desc:', len(m['desc']), '| palabras repetidas:', rep[:5])


if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2].rstrip('/') + '/')
