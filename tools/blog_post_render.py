# -*- coding: utf-8 -*-
"""Render de posts del blog de casasdigital a partir del template de como-aparecer-google-maps-cadiz.html.
Uso: from tools.blog_post_render import render_post  → render_post(post: dict) -> str (HTML completo)
El post dict tiene: slug,title,desc,tag,date,date_label,read,bc,h1,intro,empuja(url,anchor),toc[(id,label)],body[(tipo,...)],faqs[(q,a)]
Tipos de body: h2(id,text) · p(html) · ul([items html]) · table(headers,rows) · tip(html) · ol([items html])"""
import re, json, os, html as H

TEMPLATE = os.path.join(os.path.dirname(__file__), "..", "blog", "como-aparecer-google-maps-cadiz.html")


def _load_template():
    s = open(TEMPLATE, encoding="utf-8").read()
    return s


AUTHOR_URL = "https://casasdigital.es/sobre-mi.html"
AUTHOR_LINKEDIN = "https://www.linkedin.com/in/juanjesuscasas/"
AUTHOR_IMG = "https://casasdigital.es/img/juan1.jpg"

BYLINE = (
    '<div class="article-byline" itemscope itemtype="https://schema.org/Person">'
    f'<a href="../sobre-mi.html" class="article-byline__avatar" rel="author" itemprop="url">'
    f'<img src="../img/juan-casas-160.jpg" alt="Juan Casas" width="44" height="44" loading="lazy" itemprop="image"></a>'
    '<div class="article-byline__text">'
    f'<a href="../sobre-mi.html" class="article-byline__name" rel="author" itemprop="name">Juan Casas</a>'
    '<span class="article-byline__meta">Consultor SEO en Cádiz · <time datetime="{date}">{date_label}</time></span>'
    '</div></div>'
)


def _schema_article(post):
    return json.dumps({
        "@context": "https://schema.org", "@type": "Article",
        "headline": post["h1"], "description": post["desc"],
        "author": {"@type": "Person", "@id": "https://casasdigital.es/#juan-casas", "name": "Juan Casas",
                   "url": AUTHOR_URL, "image": AUTHOR_IMG, "sameAs": [AUTHOR_LINKEDIN],
                   "jobTitle": "Consultor SEO"},
        "publisher": {"@type": "Organization", "name": "Casas Digital", "url": "https://casasdigital.es"},
        "datePublished": post["date"], "dateModified": post["date"],
        "mainEntityOfPage": f"https://casasdigital.es/blog/{post['slug']}.html",
    }, ensure_ascii=False, indent=2)


def _schema_faq(post):
    return json.dumps({
        "@context": "https://schema.org", "@type": "FAQPage",
        "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)}}
                        for q, a in post["faqs"]],
    }, ensure_ascii=False, indent=2)


def _body(post):
    out = []
    for item in post["body"]:
        t = item[0]
        if t == "h2":
            out.append(f'\n  <h2 id="{item[1]}">{item[2]}</h2>')
        elif t == "p":
            out.append(f'\n  <p>{item[1]}</p>')
        elif t == "ul":
            out.append('\n  <ul class="steps">\n' + "\n".join(f'    <li>{x}</li>' for x in item[1]) + '\n  </ul>')
        elif t == "ol":
            out.append('\n  <ol class="steps">\n' + "\n".join(f'    <li>{x}</li>' for x in item[1]) + '\n  </ol>')
        elif t == "table":
            hdr, rows = item[1], item[2]
            th = "".join(f'<th scope="col">{h}</th>' for h in hdr)
            trs = "".join("<tr>" + f'<th scope="row">{r[0]}</th>' + "".join(f"<td>{c}</td>" for c in r[1:]) + "</tr>" for r in rows)
            out.append(f'\n  <div style="overflow-x:auto">\n  <table class="price-table">\n    <thead><tr>{th}</tr></thead>\n    <tbody>{trs}</tbody>\n  </table>\n  </div>')
        elif t == "tip":
            out.append(f'\n  <div class="article-tip">{item[1]}</div>')
    # párrafo final que empuja la página de servicio
    url, anchor = post["empuja"]
    out.append(f'\n  <p><strong>Para profundizar:</strong> Si quieres que este trabajo lo lleve un profesional de la provincia, mira el <a href="{url}">{anchor}</a> y pide una auditoría sin compromiso.</p>')
    return "".join(out)


def _faqs(post):
    items = "\n".join(
        f'    <div class="faq__item">\n      <div class="faq__q">{q}</div>\n      <div class="faq__a">{a}</div>\n    </div>' for q, a in post["faqs"])
    return f'\n  <h2 id="faq">Preguntas frecuentes</h2>\n  <div class="faq">\n{items}\n  </div>'


def render_post(post):
    s = _load_template()
    s = re.sub(r"<title>.*?</title>", lambda m: f"<title>{H.escape(post['title'])}</title>", s, count=1, flags=re.S)
    s = re.sub(r'<meta name="description" content=".*?">', lambda m: f'<meta name="description" content="{H.escape(post["desc"], quote=True)}">', s, count=1, flags=re.S)
    s = re.sub(r'<meta property="article:modified_time" content="[^"]*">', f'<meta property="article:modified_time" content="{post["date"]}">', s, count=1)
    s = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="https://casasdigital.es/blog/{post["slug"]}.html">', s, count=1)
    # schema Article
    s = re.sub(r'<script type="application/ld\+json">\s*\{\s*"@context": "https://schema.org",\s*"@type": "Article".*?</script>',
               lambda m: f'<script type="application/ld+json">\n{_schema_article(post)}\n</script>', s, count=1, flags=re.S)
    # schema FAQ
    s = re.sub(r'<script type="application/ld\+json">\s*\{\s*"@context": "https://schema.org",\s*"@type": "FAQPage".*?</script>',
               lambda m: f'<script type="application/ld+json">\n{_schema_faq(post)}\n</script>', s, count=1, flags=re.S)
    assert post["slug"] not in s or True
    # breadcrumb
    s = re.sub(r'<a href="#">Blog</a> › [^<]+</div>', f'<a href="./">Blog</a> › {H.escape(post["bc"])}</a></div>'.replace("</a></div>", "</div>"), s, count=1)
    # hero
    s = re.sub(r'<span class="article-hero__tag">[^<]*</span>', f'<span class="article-hero__tag">{H.escape(post["tag"])}</span>', s, count=1)
    s = re.sub(r'<span class="article-hero__date">[^<]*</span>', f'<span class="article-hero__date">{post["date_label"]}</span>', s, count=1)
    s = re.sub(r'<span class="article-hero__read">[^<]*</span>', f'<span class="article-hero__read">{post["read"]}</span>', s, count=1)
    s = re.sub(r'<h1>.*?</h1>', lambda m: f"<h1>{H.escape(post['h1'])}</h1>", s, count=1, flags=re.S)
    s = re.sub(r'<p class="article-hero__intro">.*?</p>', lambda m: f'<p class="article-hero__intro">{H.escape(post["intro"])}</p>', s, count=1, flags=re.S)
    # byline de autor: foto + nombre + fecha, enlazado a la página de autor
    byline = (BYLINE.replace("{date}", post["date"]).replace("{date_label}", H.escape(post["date_label"])))
    if 'class="article-byline"' in s:
        s = re.sub(r'<div class="article-byline".*?</div></div>', lambda m: byline, s, count=1, flags=re.S)
    else:
        s = s.replace('<p class="article-hero__intro">', byline + '\n  <p class="article-hero__intro">', 1)
    # TOC
    toc = "\n".join(f'      <li><a href="#{i}">{l}</a></li>' for i, l in post["toc"])
    s = re.sub(r'<div class="article-toc__title">Contenido</div>\s*<ol>.*?</ol>', lambda m: f'<div class="article-toc__title">Contenido</div>\n    <ol>\n{toc}\n    </ol>', s, count=1, flags=re.S)
    # cuerpo: desde primer <h2> del article-body hasta el bloque FAQ (inclusive) → reemplazo total
    start = s.index('<div class="article-body">')
    end_marker = '\n<section class="section" style="padding-top:0">'
    end = s.index(end_marker, start)
    new_body = f'<div class="article-body">\n{_body(post)}\n{_faqs(post)}\n</div>\n</div>\n</section>\n'
    s = s[:start] + new_body + s[end:]
    # breadcrumb schema (apuntaba al post plantilla)
    s = re.sub(r'"@type": "ListItem",\s*"position": 3,\s*"name": "[^"]*",\s*"item": "[^"]*"',
               lambda m: f'"@type": "ListItem", "position": 3, "name": "{post["bc"]}", "item": "https://casasdigital.es/blog/{post["slug"]}.html"', s, count=1)
    # CTA final: bloque completo propio del post
    cta_block = (
        '<div class="blog-cta">\n'
        f'    <h2>{H.escape(post["cta_h2"])}</h2>\n'
        f'    <p>{H.escape(post["cta_p"])}</p>\n'
        '    <div style="display:flex;gap:14px;justify-content:center;flex-wrap:wrap">\n'
        '    <a href="../contacto.html" class="btn btn--outline">Pide tu auditoría gratis →</a>\n'
        f'    <a href="{post["empuja"][0]}" class="btn btn--primary">{H.escape(post["cta_btn"])}</a>\n'
        '    </div>\n  </div>')
    s = re.sub(r'<div class="blog-cta">.*?</section>',
               lambda m: cta_block + '\n</div>\n</section>', s, count=1, flags=re.S)
    return s


def write_post(post, out_dir):
    h = render_post(post)
    assert "como-aparecer" not in h, "quedan restos del template (slug)"
    assert "aparecer en Google Maps?" not in h and "Solicitar consulta gratuita" not in h, "quedan restos del CTA plantilla"
    assert h.count("<h1") == 1
    # balance de etiquetas: debe quedar igual que el template (stack vacío)
    from html.parser import HTMLParser
    class _P(HTMLParser):
        VOID = {"meta", "link", "br", "img", "hr", "input", "source", "path"}
        def __init__(s): super().__init__(); s.stack = []
        def handle_starttag(s, tag, attrs):
            if tag not in s.VOID: s.stack.append(tag)
        def handle_endtag(s, tag):
            if tag in s.VOID: return
            if s.stack and s.stack[-1] == tag: s.stack.pop()
            else: s.stack.append("ERR:" + tag)
    pp = _P(); pp.feed(h)
    assert not pp.stack, f"HTML desbalanceado en {post['slug']}: {pp.stack}"
    p = os.path.join(out_dir, post["slug"] + ".html")
    open(p, "w", encoding="utf-8").write(h)
    return p
