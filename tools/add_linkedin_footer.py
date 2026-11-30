#!/usr/bin/env python3
"""Añade bloque de redes (LinkedIn) al footer de todas las páginas HTML.
Inserta la línea social justo antes del cierre </footer>. Idempotente."""
import re, glob, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LINKEDIN = "https://www.linkedin.com/in/juanjesuscasas/"

# Bloque que se inserta (una sola línea para no romper el minificado)
SOCIAL = (
    '<div class="footer__social">'
    '<a href="' + LINKEDIN + '" target="_blank" rel="noopener" aria-label="LinkedIn de Juan Casas">LinkedIn</a>'
    '</div>'
)

# CSS mínimo para que herede el estilo del footer y quede centrado bajo las zonas
CSS = (
    ".footer__social{display:flex;justify-content:center;gap:16px;margin-top:8px}"
    ".footer__social a{color:var(--gray);font-size:.85rem;display:inline-flex;align-items:center;gap:6px}"
    ".footer__social a:hover{color:var(--accent)}"
)

changed, skipped = [], []
for f in sorted(glob.glob(os.path.join(ROOT, "*.html"))):
    with open(f, encoding="utf-8") as fh:
        h = fh.read()
    if "footer__social" in h:
        skipped.append(os.path.basename(f)); continue
    if "</footer>" not in h:
        skipped.append(os.path.basename(f) + " (sin footer)"); continue
    # Insertar justo antes del primer </footer>
    new = h.replace("</footer>", SOCIAL + "\n</footer>", 1)
    # CSS: añadir al final del <style> del head si existe, si no inline en el bloque
    if "<style>" in new and ".footer__social{" not in new:
        new = new.replace("</style>", CSS + "\n</style>", 1)
    with open(f, "w", encoding="utf-8") as fh:
        fh.write(new)
    changed.append(os.path.basename(f))

print(f"MODIFICADOS: {len(changed)}")
for c in changed: print("  +", c)
print(f"\nOMITIDOS: {len(skipped)}")
for s in skipped: print("  =", s)
