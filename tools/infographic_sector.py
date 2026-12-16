#!/usr/bin/env python3
"""Genera las infografias 'proceso en 5 pasos' de las landings de sector (SVG fuente).

Uso: python3 tools/infographic_sector.py   -> escribe tools/sector_pages/img/proceso-seo-<slug>.svg
El PNG de produccion (img/proceso-seo-<slug>.png) se obtiene del SVG con un navegador:
se renderiza a 1000 px de ancho con DM Sans y se exporta a 1200 px de ancho.
Texto grande a proposito: en movil la imagen se ve a un tercio de su tamano.
"""
import os

W = 1000
HERE = os.path.dirname(os.path.abspath(__file__)) + '/sector_pages/img'
ACCENT, ACCENT2, BG, CARD, WHITE, GRAY = '#4f7df9', '#7c5cfc', '#1c1c27', '#13131a', '#f5f5f7', '#c5c5d0'

DATA = {
    'notarias': {
        'label': 'SEO PARA NOTARÍAS EN CÁDIZ',
        'title': 'El proceso en 5 pasos',
        'sub': 'Cómo trabajo el SEO de una notaría',
        'steps': [
            ('Auditoría inicial', ['Miro la web y la ficha de Google de la notaría', 'y salgo con una lista priorizada de lo que', 'hay que corregir.']),
            ('Ficha de Google Business Profile', ['Categoría, horarios, accesibilidad, fotos', 'del despacho y un sistema sencillo', 'para pedir reseñas.']),
            ('Una página por cada acto notarial', ['Herencias, testamentos, compraventas, poderes', 'y capitulaciones dejan de compartir una', 'única página genérica.']),
            ('Contenido de trámites', ['Guías que responden lo que la gente pregunta', 'antes de llamar, revisadas por el despacho', 'antes de publicarse.']),
            ('Seguimiento mensual', ['Posiciones, llamadas y visitas cada mes.', 'Se ajusta lo que no mueve y se refuerza', 'lo que sí.']),
        ]},
    'joyerias': {
        'label': 'SEO PARA JOYERÍAS EN CÁDIZ',
        'title': 'El proceso en 5 pasos',
        'sub': 'Cómo posiciono una joyería en Google',
        'steps': [
            ('Ficha de Google Business Profile', ['Categorías, horarios con festivos, fotos del', 'escaparate y un sistema sencillo para', 'pedir reseñas.']),
            ('Catálogo que posiciona', ['Categorías y fichas de producto con fotos', 'propias, precio y disponibilidad al día.']),
            ('Páginas de dinero', ['Anillos de compromiso, alianzas, compro oro,', 'relojería y reparación: una página para', 'cada familia.']),
            ('Temporadas', ['Día de la Madre, comuniones, San Valentín y', 'Navidad, trabajadas con antelación.']),
            ('Seguimiento mensual', ['Posiciones, llamadas y visitas a la tienda', 'cada mes. Se ajusta lo que no mueve y se', 'refuerza lo que sí.']),
        ]},
}
HEAD_H, CARD_H, GAP, TOP = 290, 220, 34, 330


def svg(d):
    n = len(d['steps'])
    H = TOP + n * CARD_H + (n - 1) * GAP + 96
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="\'DM Sans\',\'DejaVu Sans\',sans-serif">',
         '<defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/></linearGradient>'
         '<clipPath id="c"><rect width="%d" height="%d" rx="24"/></clipPath></defs>' % (ACCENT, ACCENT2, W, H),
         f'<g clip-path="url(#c)"><rect width="{W}" height="{H}" fill="{BG}"/>',
         f'<rect width="{W}" height="{HEAD_H}" fill="url(#g)"/>',
         f'<text x="48" y="84" font-size="22" letter-spacing="4" fill="#fff" fill-opacity=".9">{d["label"]}</text>',
         f'<text x="48" y="170" font-size="62" font-weight="700" fill="#fff">{d["title"]}</text>',
         f'<text x="48" y="232" font-size="32" fill="#fff" fill-opacity=".94">{d["sub"]}</text>']
    for i, (t, lines) in enumerate(d['steps']):
        y = TOP + i * (CARD_H + GAP)
        o.append(f'<rect x="40" y="{y}" width="{W - 80}" height="{CARD_H}" rx="16" fill="{CARD}" stroke="#ffffff" stroke-opacity=".07"/>')
        if i < n - 1:
            o.append(f'<path d="M100 {y + CARD_H} v{GAP - 11}" stroke="{ACCENT}" stroke-width="4"/>'
                     f'<path d="M93 {y + CARD_H + GAP - 14} l7 11 l7 -11 z" fill="{ACCENT}"/>')
        o.append(f'<circle cx="100" cy="{y + CARD_H / 2}" r="38" fill="{ACCENT}"/>')
        o.append(f'<text x="100" y="{y + CARD_H / 2 + 13}" text-anchor="middle" font-size="38" font-weight="700" fill="#fff">{i + 1}</text>')
        o.append(f'<text x="176" y="{y + 60}" font-size="34" font-weight="700" fill="{WHITE}">{t}</text>')
        for j, ln in enumerate(lines):
            o.append(f'<text x="176" y="{y + 108 + j * 40}" font-size="30" fill="{GRAY}">{ln}</text>')
    o.append(f'<text x="{W / 2}" y="{H - 44}" text-anchor="middle" font-size="22" fill="#9a9aa8">casasdigital.es · Juan Casas, consultor SEO en Cádiz</text></g></svg>')
    return '\n'.join(o), H


if __name__ == '__main__':
    os.makedirs(HERE, exist_ok=True)
    for slug, d in DATA.items():
        assert len(d['title']) <= 22 and len(d['sub']) <= 37 and len(d['label']) <= 27, slug
        for t, lines in d['steps']:
            assert len(t) <= 33 and 2 <= len(lines) <= 3 and all(len(x) <= 46 for x in lines), (slug, t, lines)
        s, h = svg(d)
        with open(f'{HERE}/proceso-seo-{slug}.svg', 'w', encoding='utf-8') as f:
            f.write(s)
        print(slug, W, 'x', h)
