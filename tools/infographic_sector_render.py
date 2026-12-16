"""Renderiza las infografias de sector: SVG -> PNG (1200 px de ancho) con PIL.

Uso (tras generar los SVG y tener el navegador en la pagina envoltorio):
  python3 tools/infographic_sector_render.py <dir_capturas> <alto_css>
Lee <dir>/full_<slug>.png (captura 2x del navegador) y escribe img/proceso-seo-<slug>.png.
"""
import os
import sys
from PIL import Image

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/'
SRC, DST = sys.argv[1].rstrip('/') + '/', R + 'img/'
H = int(sys.argv[2])
for slug in ('notarias', 'joyerias'):
    im = Image.open(f'{SRC}full_{slug}.png').convert('RGB')
    w, h = im.size
    assert w == 2000 and h == 2 * H, (slug, im.size)
    im = im.resize((1200, round(H * 1.2)), Image.LANCZOS)
    im = im.quantize(colors=256, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.FLOYDSTEINBERG)
    im.save(f'{DST}proceso-seo-{slug}.png', optimize=True)
    print(slug, im.size, os.path.getsize(f'{DST}proceso-seo-{slug}.png') // 1024, 'KB')
