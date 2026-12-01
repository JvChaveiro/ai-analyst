# -*- coding: utf-8 -*-
"""Gera os SVGs de fundo das páginas da galeria (estilo da casa).

Idempotente: regenera todos os SVGs a partir do gallery_config. Fundo
#EBEBEB, barra de título, banda de navegação e blocos brancos rx=8.
"""
from xml.sax.saxutils import escape

from gallery_config import PAGES, PAGE_WIDTH, RESOURCES

PLACEHOLDER = (
    '<svg width="640" height="400" viewBox="0 0 640 400" fill="none" '
    'xmlns="http://www.w3.org/2000/svg">\n'
    '<rect width="640" height="400" rx="8" fill="#EBEBEB"/>\n'
    '<path d="M0 400 L220 170 L360 300 L460 210 L640 400 Z" fill="#BDBDBD"/>\n'
    '<circle cx="480" cy="110" r="36" fill="#D1D1D1"/>\n'
    '</svg>\n'
)

HEAD = (
    '<svg width="{w}" height="{h}" viewBox="0 0 {w} {h}" fill="none" '
    'xmlns="http://www.w3.org/2000/svg">\n'
    '<rect width="{w}" height="{h}" fill="#EBEBEB"/>\n'
    '<rect x="16" y="32" width="1368" height="52" rx="8" fill="white"/>\n'
    '<text x="32" y="65" font-family="Segoe UI, sans-serif" font-size="18" '
    'font-weight="700" fill="#242424">{titulo}</text>\n'
    '<rect x="16" y="92" width="1368" height="74" rx="8" fill="white"/>\n'
)


def main():
    RESOURCES.mkdir(parents=True, exist_ok=True)
    for page in PAGES:
        if not page.get("svg"):
            continue
        parts = [HEAD.format(w=PAGE_WIDTH, h=page["height"], titulo=escape(page["name"]))]
        for x, y, w, h in page["blocks"]:
            parts.append(
                f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="white"/>\n'
            )
        parts.append("</svg>\n")
        destino = RESOURCES / page["svg"]
        destino.write_text("".join(parts), encoding="utf-8", newline="\n")
        print("gerado:", destino.name)
    destino = RESOURCES / "gallery_placeholder_image.svg"
    destino.write_text(PLACEHOLDER, encoding="utf-8", newline="\n")
    print("gerado:", destino.name)


if __name__ == "__main__":
    main()
