# -*- coding: utf-8 -*-
"""Diseño web pages · contenido único por municipio: zonas (tools/dw_local/<slug>.txt), casos de la flota y puentes."""
import os

_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "dw_local")

DW_ZONES_TAG = "Zonas de {name}"
DW_ZONES_TITLE = "En qué zonas de {name} se busca lo que vendes (y qué página necesita cada una)"
DW_FLEET_TAG = "Casos reales"
DW_FLEET_TITLE = "Webs propias que hice y hoy posicionan en la bahía"
DW_FLEET_INTRO = ("No enseño capturas de herramientas de pago. Estas webs son propias: las diseñé, escribí sus textos "
                  "y las gestiono, y hoy salen en Google por búsquedas de su ciudad. Es el mismo método que aplico a "
                  "la web de tu negocio.")
DW_BRIDGE = ("¿Aún no tienes web, o la tuya es una web del Kit Digital que no posiciona? Mira el {link}: "
             "desde 300 €, con la base SEO incluida.")
DW_HUB_COMPARE_INTRO = ("La estructura de una web cambia según el municipio: no necesita lo mismo un comercio del "
                        "casco de Cádiz que un chiringuito de Valdelagrana o un taller de un polígono. Esta tabla "
                        "resume lo que tengo en cuenta en cada zona antes de decidir qué páginas llevará tu web.")


def dw_local(slug):
    """Devuelve dict(intro=..., zones=[(titulo, texto), ...]) o None si el municipio no tiene ficha."""
    path = os.path.join(_DIR, slug + ".txt")
    if not os.path.exists(path):
        return None
    intro, zones = "", []
    for line in open(path, encoding="utf-8").read().splitlines():
        line = line.strip()
        if not line:
            continue
        if line.lower().startswith("intro:"):
            intro = line[6:].strip()
        elif line.startswith("- "):
            title, _, body = line[2:].partition(" | ")
            zones.append((title.strip(), body.strip()))
    if not intro or not zones:
        raise ValueError("dw_local sin intro o sin zonas: " + path)
    return {"intro": intro, "zones": zones}
